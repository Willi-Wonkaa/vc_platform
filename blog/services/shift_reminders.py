"""Напоминания волонтёрам о сменах в Telegram (через очередь bot_outbox).

Кому: всем с одобренным решением по смене (ApplicationShiftDecision.approved) и
реальным Telegram-чатом. Когда (время — из таблицы Const, ниже значения по умолчанию):
  evening — накануне в 20:00 по Москве: «завтра смена»;
  morning — за 3 часа до начала;
  qr      — за 30 минут: «покажи QR в штабе — /get_qr».
Каждое уходит один раз (таблица shift_reminders). Если человека одобрили поздно и
наступило сразу несколько напоминаний, отправляется только самое свежее, остальные
помечаются пропущенными — без пачки устаревших сообщений.

Вызывается диспетчером уведомлений бота (tg_bot/notifier.py) раз в минуту.
"""
from datetime import datetime, time, timedelta

from django.db import close_old_connections
from django.utils import timezone

from data_base import data_controller as dc
from blog.services.notifications import _has_telegram_chat, notify_user
from tg_bot.templates_loader import render

KINDS = ('evening', 'morning', 'qr')  # по возрастанию времени отправки


def _settings():
    return {
        'evening_hour': dc.get_const('reminder_evening_hour', 20.0),
        'morning_hours': dc.get_const('reminder_morning_hours_before', 3.0),
        'qr_minutes': dc.get_const('reminder_qr_minutes_before', 30.0),
    }


def due_times(start_time, cfg) -> dict:
    """Момент отправки каждого напоминания для смены, начинающейся в start_time."""
    local_start = timezone.localtime(start_time)
    hour = int(cfg['evening_hour'])
    minute = int(round((cfg['evening_hour'] - hour) * 60))
    evening = timezone.make_aware(
        datetime.combine(local_start.date() - timedelta(days=1), time(hour, minute)),
        timezone.get_current_timezone(),
    )
    return {
        'evening': evening,
        'morning': start_time - timedelta(hours=cfg['morning_hours']),
        'qr': start_time - timedelta(minutes=cfg['qr_minutes']),
    }


def _place(shift) -> str:
    """Место смены ссылкой на карту (2026-11-13): своя ссылка локации или поиск в
    Яндекс.Картах по названию; у смены нет локации — локация позиции."""
    from html import escape
    from urllib.parse import quote
    location = shift.location or shift.event.location
    if location is None:
        return render('notify/reminder_place_unknown')
    url = location.map_link or f'https://yandex.ru/maps/?text={quote(location.name)}'
    return render('notify/reminder_place', url=escape(url, quote=True), place=escape(location.name))


def _time(shift) -> str:
    start, end = timezone.localtime(shift.start_time), timezone.localtime(shift.end_time)
    return f'{start:%H:%M}–{end:%H:%M}' if end > start else f'начало в {start:%H:%M}'


def reminder_text(kind: str, shift, cfg, lead=None, preview=False) -> str:
    """Тексты — tg_bot/templates_text/notify/reminder_*.txt. В каждом — время смены и
    место со ссылкой, чтобы никто не перепутал точку, и как отметиться (2026-11-15):
    волонтёру — «✋ Отметиться на смене» (/checkin), QR — запасной путь; `lead` —
    тим-лидер функции: перекличка /rollcall, подтверждение запросов, за 30 минут —
    ссылка на сканер (если у сайта есть HTTPS-адрес)."""
    from html import escape
    from blog.services.position_pool import position_full_title
    common = {'title': escape(position_full_title(shift.event)), 'time': _time(shift), 'place': _place(shift)}
    minutes = int(cfg['qr_minutes'])
    if kind == 'evening':
        return render('notify/reminder_evening', date=shift.day.strftime('%d.%m'), **common)
    if kind == 'morning':
        hours = _settings_hours(cfg['morning_hours'])
        if lead is not None:
            return render('notify/reminder_morning_lead', hours=hours, minutes=minutes, **common)
        window = int(dc.get_const('checkin_window_minutes', default=30))
        return render('notify/reminder_morning', hours=hours, window=window, **common)
    if lead is not None:
        # preview — прогноз очереди: не выпускаем токен входа (это запись в БД).
        url = SCANNER_PREVIEW if preview and scanner_link_available() else ('' if preview else scanner_link(lead))
        scanner = render('notify/reminder_lead_scanner', url=url) if url else ''
        return render('notify/reminder_lead', minutes=minutes, scanner=scanner, **common)
    return render('notify/reminder_qr', minutes=minutes, **common)


SCANNER_LINK_TTL = timedelta(hours=1)
SCANNER_PREVIEW = '(ссылка на сканер — при отправке)'


def scanner_link_available() -> bool:
    from django.conf import settings
    return (settings.WEBAPP_URL or '').startswith('https://')


def scanner_link(user) -> str:
    """Тим-лидеру перед сменой: вход без пароля сразу в сканер QR. Многоразовая, живёт час
    (2026-11-13). Без HTTPS-адреса сайта ссылку не построить — тогда обычное напоминание."""
    from html import escape
    from urllib.parse import quote
    from django.conf import settings
    from django.urls import reverse
    from blog.services.web_auth import issue_reusable_auth_token
    base = (settings.WEBAPP_URL or '').rstrip('/')
    if not base.startswith('https://'):
        return ''
    token = issue_reusable_auth_token(user, SCANNER_LINK_TTL)
    return escape(f"{base}/auth/tg/{token.token}/?next={quote(reverse('qr_scanner'))}", quote=True)


def _settings_hours(value: float) -> str:
    n = int(value) if float(value).is_integer() else value
    if isinstance(n, int):
        if n % 10 == 1 and n % 100 != 11:
            return f'{n} час'
        if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
            return f'{n} часа'
        return f'{n} часов'
    return f'{n} ч'


def _targets(now, until):
    """[(user, shift, kinds, is_lead)] — кому какие напоминания положены по сменам, стартующим
    в (now, until]. Общий отбор для отправки и прогноза очереди оповещений (REQ-ADM-004).
    Тим-лидеры функций (2026-11-13): за 30 мин — ссылка на сканер вместо своего QR;
    тем, кто сам на смену не записан, приходят только «утро» и «за 30 мин»."""
    decisions = dc.approved_shift_decisions_starting_between(now, until)
    leads = {(user.id, shift.id): (user, shift) for user, shift in dc.team_lead_shifts_starting_between(now, until)}
    result, seen = [], set()
    for decision in decisions:
        user, shift = decision.application.user, decision.shift
        if (user.id, shift.id) in seen or not _has_telegram_chat(user):
            continue
        seen.add((user.id, shift.id))
        result.append((user, shift, KINDS, (user.id, shift.id) in leads))
    for key, (user, shift) in leads.items():
        if key in seen or not _has_telegram_chat(user):
            continue
        result.append((user, shift, ('morning', 'qr'), True))
    return result


def _text(kind, shift, cfg, user, is_lead, preview=False):
    lead = user if is_lead and kind in ('morning', 'qr') else None
    return reminder_text(kind, shift, cfg, lead=lead, preview=preview)


def enqueue_due_shift_reminders(now=None) -> int:
    """Ставит в очередь наступившие напоминания. Возвращает число отправленных."""
    close_old_connections()  # бот — долгоживущий процесс, соединение могло протухнуть
    now = now or timezone.now()
    cfg = _settings()
    sent = 0
    # Самое раннее напоминание — накануне вечером, т.е. не дальше ~2 суток до старта.
    for user, shift, kinds, is_lead in _targets(now, now + timedelta(days=2)):
        times = due_times(shift.start_time, cfg)
        due = [kind for kind in kinds if times[kind] <= now]
        if not due:
            continue
        done = dc.shift_reminder_kinds(user, shift)
        if due[-1] in done:
            continue
        for kind in due[:-1]:
            if kind not in done:
                dc.create_shift_reminder(user, shift, kind, sent=False)
        dc.create_shift_reminder(user, shift, due[-1], sent=True)
        notify_user(user, _text(due[-1], shift, cfg, user, is_lead), kind='shift_reminder')
        sent += 1
    return sent


def planned(now, until) -> list:
    """Прогноз (REQ-ADM-004): какие напоминания уйдут до `until`, кому и когда — по тем же
    правилам, что `enqueue_due_shift_reminders`, без отправки и записи. Уже наступившие:
    уйдёт только самое свежее (в ближайшую минуту), остальные будут пропущены.
    → [{key, user, kind, text, when, send}], `send()` — отправить сейчас с отметкой
    ShiftReminder, чтобы по расписанию оно не ушло второй раз."""
    cfg = _settings()
    result = []
    for user, shift, kinds, is_lead in _targets(now, until + timedelta(days=2)):
        times = due_times(shift.start_time, cfg)
        done = dc.shift_reminder_kinds(user, shift)
        due = [kind for kind in kinds if times[kind] <= now]
        upcoming = [(kind, times[kind]) for kind in kinds if times[kind] > now and kind not in done]
        if due and due[-1] not in done:
            upcoming.insert(0, (due[-1], now))
        for kind, when in upcoming:
            if when > until:
                continue
            result.append({
                'key': f'shift_reminder:{user.id}:{shift.id}:{kind}', 'user': user, 'kind': 'shift_reminder',
                'text': _text(kind, shift, cfg, user, is_lead, preview=True), 'when': when,
                'source': 'Напоминания о сменах (blog/services/shift_reminders.py)',
                'send': _sender(user, shift, kind, cfg, is_lead),
            })
    return result


def _sender(user, shift, kind, cfg, is_lead):
    def send(by=None):
        dc.create_shift_reminder(user, shift, kind, sent=True)
        return notify_user(user, _text(kind, shift, cfg, user, is_lead), kind='shift_reminder')
    return send
