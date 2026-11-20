"""Очередь оповещений для техадмина (REQ-ADM-004; documentation/specs/admin.md).

Одна лента того, что бот пришлёт людям:
- записи `bot_outbox` (в очереди; по флажку «история» — отправленные/ошибки/отменённые за 7 дней);
- прогноз планировщиков — что они отправят сами и когда. Прогноз строит каждый планировщик
  своими же правилами отбора (`shift_reminders.planned`, `birthdays.planned`,
  `tg_bot.services.planned_feedback_requests`), без отправки и без записи.

Действия: «отправить сейчас» (очереди — срок «сейчас»; запланированному — в очередь сразу
и отметка планировщика «уже отправлено»), ручное добавление к сроку, отмена ожидающего.
"""
import datetime
import json
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Callable, Optional

from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.html import strip_tags

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger, actor
from blog.services.formatting import fmt_dt
from blog.services.notifications import _has_telegram_chat, enqueue

logger = get_web_logger(__name__)

DEFAULT_LIMIT = 50
HORIZON = timedelta(days=14)        # насколько вперёд строим прогноз планировщиков
HISTORY = timedelta(days=7)         # «история» — отправленное/ошибки/отменённое за неделю
TEXT_LIMIT = 80
ELLIPSIS = '.....'

KIND_LABELS = {
    'shift_reminder': 'Напоминание о смене',
    'feedback_request': 'Запрос оценки мероприятия',
    'birthday_greeting': 'Поздравление с днём рождения',
    'birthday_team': 'ДР на смене (тим-лидерам)',
    'broadcast': 'Рассылка о мероприятии',
    'manual': 'Добавлено вручную',
    'other': 'Прочее (заявки, ссылки, роли…)',
}
STATUS_LABELS = {
    'planned': 'запланировано', 'pending': 'в очереди', 'sent': 'отправлено',
    'failed': 'ошибка', 'cancelled': 'отменено',
}
STATUS_PILLS = {'planned': 'info', 'pending': 'warning', 'sent': 'success', 'failed': 'danger', 'cancelled': 'neutral'}
QUEUE_SOURCE = 'Очередь bot_outbox'
FEEDBACK_SOURCE = 'Запрос оценки (tg_bot/services/feedback_queue.py)'


def shorten(text: str, limit: int = TEXT_LIMIT) -> str:
    """Текст без HTML в одну строку; длинный — «текст текст.....»."""
    plain = ' '.join(strip_tags(text or '').split())
    if len(plain) <= limit:
        return plain
    return plain[:limit].rstrip() + ELLIPSIS


@dataclass
class QueueItem:
    key: str
    user: object
    chat_id: str
    kind: str
    text: str
    when: datetime.datetime
    status: str
    source: str
    queued_at: Optional[datetime.datetime] = None   # None — «по расписанию»
    send: Optional[Callable] = field(default=None, repr=False)
    outbox_id: Optional[int] = None
    error: str = ''

    @property
    def kind_label(self):
        return KIND_LABELS.get(self.kind, self.kind)

    @property
    def status_label(self):
        return STATUS_LABELS[self.status]

    @property
    def status_pill(self):
        return STATUS_PILLS[self.status]

    @property
    def short_text(self):
        return shorten(self.text)

    @property
    def full_text(self):
        return strip_tags(self.text or '').strip()

    @property
    def when_label(self):
        return fmt_dt(self.when)

    @property
    def queued_label(self):
        return fmt_dt(self.queued_at) if self.queued_at else 'по расписанию'

    @property
    def can_send_now(self):
        return self.status == 'planned' or (self.status == 'pending' and self.when > timezone.now())

    @property
    def can_cancel(self):
        return self.status == 'pending'


def outbox_kind(item) -> str:
    """Тип записи bot_outbox для показа (пустой kind: с кнопкой «Подать заявку» — рассылка, иначе прочее)."""
    if item.kind:
        return item.kind
    return 'broadcast' if item.apply_event_id else 'other'


def _outbox(now, include_history):
    statuses = ['pending'] + (['sent', 'failed', 'cancelled'] if include_history else [])
    rows = dc.outbox_items(statuses, since=None)
    if include_history:
        rows = [r for r in rows if r.status == 'pending' or (r.sent_at or r.created_at) >= now - HISTORY]
    users = {u.telegram_id: u for u in dc.users_qs().filter(telegram_id__in={r.chat_id for r in rows})}
    items = []
    for r in rows:
        if r.status == 'sent':
            when = r.sent_at or r.created_at
        elif r.status == 'pending':
            when = max(r.send_after or r.created_at, r.created_at)
        else:
            when = r.send_after or r.created_at
        source = QUEUE_SOURCE + (f' · добавил(а) {r.created_by.full_name}' if r.created_by_id else '')
        items.append(QueueItem(
            key=f'outbox:{r.pk}', user=users.get(r.chat_id), chat_id=r.chat_id, kind=outbox_kind(r),
            text=r.text, when=when, status=r.status, source=source, queued_at=r.created_at,
            outbox_id=r.pk, error=r.last_error or '',
        ))
    return items


def _feedback_planned(now):
    from tg_bot.services import planned_feedback_requests, FEEDBACK_DELAY_HOURS
    from tg_bot.templates_loader import render
    result = []
    for p in planned_feedback_requests():
        user, event = p.user, p.event_day.event
        if not _has_telegram_chat(user):
            continue
        when = max(p.event_day.end_time + timedelta(hours=FEEDBACK_DELAY_HOURS), now)
        result.append({
            'key': f'feedback_request:{p.pk}', 'user': user, 'kind': 'feedback_request',
            'text': render('notify/feedback_request', title=event.title), 'when': when,
            'source': FEEDBACK_SOURCE, 'send': _feedback_sender(p),
        })
    return result


def _feedback_sender(participation):
    def send(by=None):
        from tg_bot.templates_loader import render
        event = participation.event_day.event
        dc.mark_feedback_requested(participation)
        return enqueue(participation.user.telegram_id, render('notify/feedback_request', title=event.title),
                       kind='feedback_request', rating_event=event, created_by=by)
    return send


def _planned(now):
    from blog.services import birthdays, shift_reminders
    until = now + HORIZON
    rows = shift_reminders.planned(now, until) + birthdays.planned(now, until)
    rows += [r for r in _feedback_planned(now) if r['when'] <= until]
    return [QueueItem(
        key=r['key'], user=r['user'], chat_id=r['user'].telegram_id, kind=r['kind'], text=r['text'],
        when=r['when'], status='planned', source=r['source'], send=r['send'],
    ) for r in rows]


def collect(now=None, user_ids=None, kind=None, include_history=False) -> list:
    """Вся лента (очередь + прогноз), отфильтрованная и отсортированная по времени прихода."""
    now = now or timezone.now()
    items = _outbox(now, include_history) + _planned(now)
    if user_ids:
        wanted = {int(u) for u in user_ids}
        items = [i for i in items if i.user is not None and i.user.pk in wanted]
    if kind:
        items = [i for i in items if i.kind == kind]
    items.sort(key=lambda i: (i.when, i.key))
    return items


def listing(user_ids=None, kind=None, include_history=False, limit=DEFAULT_LIMIT) -> dict:
    """Для страницы: первые `limit` элементов ленты и общее число."""
    items = collect(user_ids=user_ids, kind=kind, include_history=include_history)
    return {'items': items[:limit], 'total': len(items), 'limit': limit, 'has_more': len(items) > limit}


def parse_limit(value) -> int:
    try:
        return max(DEFAULT_LIMIT, min(int(value), 5000))
    except (TypeError, ValueError):
        return DEFAULT_LIMIT


def parse_user_ids(values) -> list:
    return [int(v) for v in values if str(v).isdigit()]


def kind_choices():
    return list(KIND_LABELS.items())


def picker_preselect(user_ids) -> str:
    """Выбранные в фильтре люди для `data-preselect` user-picker: JSON [{id,label}]."""
    if not user_ids:
        return ''
    return json.dumps([{'id': u.pk, 'label': u.full_name} for u in dc.users_qs().filter(pk__in=user_ids)],
                      ensure_ascii=False)


def send_now(key: str, by=None) -> bool:
    """«Отправить сейчас». Очередь — срок «сейчас»; запланированное — в очередь сразу с
    отметкой планировщика (повторно по расписанию не уйдёт). False — элемент не найден."""
    if key.startswith('outbox:'):
        outbox_id = key.split(':', 1)[1]
        return outbox_id.isdigit() and dc.set_outbox_send_after(int(outbox_id), timezone.now(), by=by)
    for item in _planned(timezone.now()):
        if item.key == key:
            item.send(by)
            logger.info('Очередь оповещений: «%s» отправлено сейчас (%s), %s', key, item.kind, actor(by))
            return True
    return False


def cancel(outbox_id, by=None) -> bool:
    return str(outbox_id).isdigit() and dc.cancel_outbox(int(outbox_id), by=by)


def parse_when(date_str: str, time_str: str, now=None):
    """Дата `YYYY-MM-DD` + время `HH:MM` по Москве → aware; пусто — «сейчас»."""
    now = now or timezone.now()
    date_str, time_str = (date_str or '').strip(), (time_str or '').strip()
    if not date_str and not time_str:
        return now
    local = timezone.localtime(now)
    try:
        day = datetime.date.fromisoformat(date_str) if date_str else local.date()
        clock = datetime.datetime.strptime(time_str, '%H:%M').time() if time_str else datetime.time(0, 0)
    except ValueError:
        raise ValidationError('Не удалось разобрать дату или время.')
    return timezone.make_aware(datetime.datetime.combine(day, clock), timezone.get_current_timezone())


def add_manual(user_ids, text: str, when, by) -> dict:
    """Поставить сообщение выбранным людям к сроку `when`. → {'queued': n, 'skipped': [ФИО без Telegram]}."""
    text = (text or '').strip()
    if not text:
        raise ValidationError('Введите текст оповещения.')
    users = list(dc.users_qs().filter(pk__in=parse_user_ids(user_ids)))
    if not users:
        raise ValidationError('Выберите получателей.')
    queued, skipped = 0, []
    for user in users:
        if not _has_telegram_chat(user):
            skipped.append(user.full_name)
            continue
        enqueue(user.telegram_id, text, kind='manual', send_after=when, created_by=by)
        queued += 1
    logger.info('Очередь оповещений: добавлено вручную %s сообщ. на %s, %s', queued, when, actor(by))
    return {'queued': queued, 'skipped': skipped}
