"""Отметка на смене через бота: запросы волонтёров и перекличка тим-лидера.

Нужна на случай, когда сайт недоступен, а бот работает (documentation/checkin.md).
Здесь — только правила и данные (синхронно); тексты и Telegram — tg_bot.

Запрос волонтёра «Отметиться»: за смену первый — «пришёл», второй — «пообедал»,
третий — «ухожу». Доступен с `checkin_window_minutes` (Const, 30) до начала смены и до
её конца. Подтверждает тим-лидер позиции или волонтёр штаба (функция HQ_FUNCTION) с
любой сменой в этот день на том же мероприятии; менеджер — тоже. Отметки — те же,
что у QR-сканера (вход/выход с фактическим временем, обед).

Перекличка: ТЛ позиции получает шапку со статистикой и по строке на волонтёра
(сначала неотмеченные по алфавиту, затем отмеченные); отметка — общий
attendance.set_participation_status. Любая отметка из другого места (сайт, QR,
запрос) подхватывается циклом бота: roll_call_changes / close_satisfied_requests.
"""
import datetime

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger
from blog.services.roles import has_manager_access, is_team_leader_of_event
from blog.services.handouts import has_default_meal

logger = get_web_logger(__name__)

HQ_FUNCTION = 'Реализация волонтёрской программы и организация работы волонтёров'
KIND_ORDER = ('arrival', 'meal', 'exit')
ROLL_STATUSES = ('attended', 'absent_unexcused', 'absent_excused')


def _window():
    return datetime.timedelta(minutes=int(dc.get_const('checkin_window_minutes', default=30)))


def _name(user, middle=False):
    parts = [user.last_name, user.first_name] + ([user.middle_name] if middle else [])
    return ' '.join(p for p in parts if p) or (f'@{user.telegram_username}' if user.telegram_username else f'#{user.pk}')


# --- Запрос волонтёра -------------------------------------------------------

def _state(user, shift):
    """Что уже отмечено на смене: (пришёл, поел, ушёл, есть_вход_по_времени)."""
    part = dc.participations_qs().filter(user=user, event_day=shift).first()
    record = dc.shift_attendance_qs().filter(user=user, shift=shift).first()
    arrived = bool(part and part.status == 'attended')
    ate = has_default_meal(user, shift)
    exited = bool(record and record.exited_at)
    return arrived, ate, exited, bool(record and record.entered_at)


def _next_kind(user, shift):
    arrived, ate, exited, entered = _state(user, shift)
    if not arrived:
        return 'arrival'
    if not ate:
        return 'meal'
    if entered and not exited:
        return 'exit'
    return None


def _satisfied(request):
    arrived, ate, exited, _ = _state(request.user, request.shift)
    return {'arrival': arrived, 'meal': ate, 'exit': exited}[request.kind]


def checkin_target(user, now=None):
    """Смена и следующий шаг для «Отметиться»: {'shift', 'kind'} или {'error', ...}.

    error: no_shift — нет принятой смены сегодня/впереди; too_early (+opens_at);
    pending — прошлый запрос ещё ждёт решения; done — всё отмечено."""
    now = now or timezone.now()
    shifts = list(
        dc.event_shifts_qs().filter(participations__user=user, end_time__gte=now)
        .exclude(event__event_status='finished')
        .select_related('event__event_group').order_by('start_time').distinct()
    )
    if not shifts:
        return {'error': 'no_shift'}
    open_shifts = [s for s in shifts if s.start_time - _window() <= now]
    if not open_shifts:
        return {'error': 'too_early', 'shift': shifts[0], 'opens_at': shifts[0].start_time - _window()}
    for shift in open_shifts:
        if dc.checkin_requests_qs().filter(user=user, shift=shift, status='pending').exists():
            return {'error': 'pending', 'shift': shift}
        kind = _next_kind(user, shift)
        if kind:
            return {'shift': shift, 'kind': kind}
    return {'error': 'done', 'shift': open_shifts[0]}


def _hq_users(shift):
    if not shift.event.event_group_id:
        return []
    from blog.services import hq
    assigned = hq.hq_users(shift.event.event_group_id, shift.day)  # назначенный штаб дня (REQ-ROLE-002)
    ids = dc.participations_qs().filter(
        event_day__day=shift.day, event_day__event__event_group_id=shift.event.event_group_id,
        event_day__event__category_map__category__kind='function',
        event_day__event__category_map__category__name=HQ_FUNCTION,
    ).values_list('user_id', flat=True)
    by_function = list(dc.users_qs().filter(pk__in=ids))
    return assigned + [u for u in by_function if u.pk not in {a.pk for a in assigned}]


def _team_leads(shift):
    ids = dc.event_staff_qs().filter(event=shift.event, staff_role='team_lead').values_list('user_id', flat=True)
    return list(dc.users_qs().filter(pk__in=ids))


def checkin_recipients(shift, exclude=None):
    """ТЛ позиции + штаб этого дня (без выключивших запросы), только с Telegram."""
    seen, out = set(), []
    for user in _team_leads(shift) + [u for u in _hq_users(shift) if not u.checkin_requests_muted]:
        if user.pk in seen or not user.telegram_id or (exclude and user.pk == exclude.pk):
            continue
        seen.add(user.pk)
        out.append(user)
    return out


def request_card(request):
    """Данные для сообщения подтверждающим: ФИО, футболка, позиция, время смены."""
    from blog.services.formatting import fmt_time
    from blog.services.position_pool import position_full_title
    user, shift = request.user, request.shift
    return {
        'name': _name(user, middle=True),
        'tshirt': user.get_tshirt_size_display() if user.tshirt_size else '',
        'position': position_full_title(shift.event),
        'shift': f'{shift.day:%d.%m} {fmt_time(shift.start_time)}–{fmt_time(shift.end_time)}',
        'kind': request.kind,
    }


def request_checkin(user, now=None):
    """Создать запрос: {'request', 'recipients', 'card'} или {'error', ...} из checkin_target."""
    target = checkin_target(user, now)
    if target.get('error'):
        return target
    shift = target['shift']
    recipients = checkin_recipients(shift, exclude=user)
    if not recipients:
        return {'error': 'no_recipients', 'shift': shift}
    request = dc.create_checkin_request(user, shift, target['kind'])
    return {'request': request, 'recipients': recipients, 'card': request_card(request)}


def can_decide(operator, shift):
    if has_manager_access(operator) or is_team_leader_of_event(operator, shift.event_id):
        return True
    return any(u.pk == operator.pk for u in _hq_users(shift))


@transaction.atomic
def decide(request_id, operator, approve):
    """Подтвердить/отклонить. Повторное решение не меняет первое (вернёт запрос как есть)."""
    request = dc.checkin_requests_qs().select_for_update().select_related(
        'user', 'shift__event__event_group').get(pk=request_id)
    if not can_decide(operator, request.shift):
        raise PermissionDenied('Подтверждать отметку может тим-лидер позиции или штаб.')
    if request.status != 'pending':
        return request
    if not approve:
        return dc.decide_checkin_request(request, 'rejected', operator)
    if _satisfied(request):
        return dc.decide_checkin_request(request, 'closed', operator)
    _apply(request, operator, timezone.now())
    logger.info('Отметка через бота: request=%s kind=%s user=%s by=%s',
                request.pk, request.kind, request.user_id, operator.pk)
    return dc.decide_checkin_request(request, 'approved', operator)


def _apply(request, operator, now):
    from blog.services.handouts import change_handout
    from blog.services.qr_attendance import _set_attendance
    user, shift = request.user, request.shift
    if shift.event.event_status == 'finished':
        raise ValidationError('Позиция завершена.')
    if request.kind == 'arrival':
        _set_attendance(operator, user, shift, {'in': True}, now)
    elif request.kind == 'meal':
        change_handout(user, shift, operator, 'lunch', True, now)
    else:
        _set_attendance(operator, user, shift, {'in': True, 'out': True}, now)


def set_muted(user, muted):
    dc.set_checkin_requests_muted(user, muted)
    user.checkin_requests_muted = muted


def close_satisfied_requests():
    """Ждущие запросы, уже выполненные иначе (сайт, QR, перекличка), закрываются."""
    closed = 0
    for request in dc.checkin_requests_qs().filter(status='pending').select_related('user', 'shift'):
        if _satisfied(request):
            dc.decide_checkin_request(request, 'closed', None)
            closed += 1
    return closed


def checkin_sync_plan():
    """Решённые запросы, чьи сообщения у получателей ещё не переписаны."""
    rows = (dc.checkin_requests_qs().filter(messages_synced=False)
            .select_related('user', 'decided_by', 'shift__event__event_group').prefetch_related('messages'))
    return [{'request': r, 'card': request_card(r), 'messages': [(m.chat_id, m.message_id) for m in r.messages.all()],
             'decided_by': _name(r.decided_by) if r.decided_by else ''} for r in rows]


# --- Перекличка тим-лидера --------------------------------------------------

def roll_call_shifts(operator, now=None):
    """Смены сегодня (и идущие) на позициях, где operator — тим-лидер."""
    now = now or timezone.now()
    events = dc.event_staff_qs().filter(user=operator, staff_role='team_lead').values_list('event_id', flat=True)
    return list(dc.event_shifts_qs().filter(event_id__in=events, day=timezone.localdate(), end_time__gte=now - datetime.timedelta(hours=12))
                .exclude(event__event_status='finished').select_related('event__event_group').order_by('start_time'))


def start_roll_call(operator, shift_id, chat_id):
    shift = dc.event_shifts_qs().select_related('event__event_group').get(pk=shift_id)
    if not (has_manager_access(operator) or is_team_leader_of_event(operator, shift.event_id)):
        raise PermissionDenied('Перекличку проводит тим-лидер позиции.')
    users = [p.user for p in dc.participations_qs().filter(event_day=shift).select_related('user')]
    dc.close_roll_calls(shift, operator)
    return dc.create_roll_call(shift, operator, chat_id, users)


def _statuses(roll_call):
    return dict(dc.participations_qs().filter(event_day=roll_call.shift).values_list('user_id', 'status'))


def roll_call_view(roll_call):
    """{'stats', 'pending': [...], 'marked': [...]} — каждое по алфавиту."""
    statuses = _statuses(roll_call)
    items = []
    for entry in roll_call.entries.select_related('user'):
        status = statuses.get(entry.user_id, 'pending')
        items.append({'entry': entry, 'name': _name(entry.user), 'status': status})
    items.sort(key=lambda i: i['name'].casefold())
    pending = [i for i in items if i['status'] == 'pending']
    marked = [i for i in items if i['status'] != 'pending']
    arrived = sum(1 for i in marked if i['status'] == 'attended')
    return {'stats': {'total': len(items), 'arrived': arrived, 'marked': len(marked), 'left': len(pending)},
            'pending': pending, 'marked': marked, 'shift': roll_call.shift}


def roll_call_mark(operator, entry_id, status):
    if status not in ROLL_STATUSES:
        raise ValidationError('Неизвестная отметка.')
    from blog.services.attendance import set_participation_status
    entry = dc.roll_call_entries_qs().select_related('roll_call__shift__event').get(pk=entry_id)
    part = dc.participations_qs().select_related('event_day__event', 'user').get(
        user_id=entry.user_id, event_day=entry.roll_call.shift)
    if part.status != status:
        set_participation_status(operator, part, status, source='бот, перекличка')
    return entry


def roll_call_star(operator, entry_id):
    """«Крутышка» из переклички: (теперь_стоит, имя, статус)."""
    from blog.services.stars import toggle_star
    entry = dc.roll_call_entries_qs().select_related('roll_call__shift', 'user').get(pk=entry_id)
    part = dc.participations_qs().select_related('event_day__event', 'user').get(
        user_id=entry.user_id, event_day=entry.roll_call.shift)
    return toggle_star(operator, part), _name(entry.user), part.status


def starred_user_ids(roll_call):
    return set(dc.volunteer_stars_qs().filter(shift=roll_call.shift).values_list('user_id', flat=True))


def roll_call_changes(roll_call):
    """Строки, у которых показанный в чате статус разошёлся с реальным."""
    statuses = _statuses(roll_call)
    out = []
    for entry in roll_call.entries.select_related('user'):
        status = statuses.get(entry.user_id, 'pending')
        if status != entry.shown_status:
            out.append({'entry': entry, 'name': _name(entry.user), 'status': status})
    return out


def active_roll_calls():
    """Открытые переклички сегодняшних смен — их подтягивает цикл бота."""
    return list(dc.roll_calls_qs().filter(closed_at__isnull=True, shift__day=timezone.localdate())
                .select_related('shift__event'))
