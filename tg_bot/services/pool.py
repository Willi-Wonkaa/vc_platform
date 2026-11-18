"""Сервисы бота: домен «pool» — /events по мероприятиям и заявка в пул (REQ-BOT-006, REQ-APP-003).

Синхронные функции; хендлеры (async) зовут их через sync_to_async. Правила пула —
`blog/services/application_pool.py`.
"""
from datetime import date

from ._common import *  # noqa: F401,F403
from .users import get_user, is_guest
from blog.services import application_pool


def pool_events(user_id: int = None) -> list:
    """Мероприятия с открытым набором: [{'group_id', 'title', 'days': [date…],
    'my_days': [date…]|None (если у человека есть заявка в пул), 'request_id'}].
    Дни — будущие смены с открытым набором в позициях мероприятия."""
    close_old_connections()
    groups = {}
    for shift in dc.pool_open_shifts_qs(None, timezone.localdate()).order_by('day'):
        group = shift.event.event_group
        item = groups.setdefault(group.id, {'group_id': group.id, 'title': group.title, 'days': [],
                                            'my_days': None, 'request_id': None})
        if shift.day not in item['days']:
            item['days'].append(shift.day)
    if user_id:
        for req in dc.pool_requests_qs().filter(user_id=user_id, status='active', event_group_id__in=list(groups)):
            groups[req.event_group_id]['my_days'] = application_pool.request_day_list(req)
            groups[req.event_group_id]['request_id'] = req.id
    return sorted(groups.values(), key=lambda g: g['days'][0])


def pool_event(user_id: int, group_id: int):
    return next((g for g in pool_events(user_id) if g['group_id'] == group_id), None)


def submit_pool_request(user_id: int, group_id: int, day_isos, comment: str = ''):
    """Подать заявку в пул из бота (повторно — меняет дни/комментарий).
    Возвращает (request|None, код ошибки|None): need_registration, not_found, blacklisted,
    closed, no_days, bad_days."""
    close_old_connections()
    user = get_user(user_id)
    if is_guest(user):
        return None, 'need_registration'
    group = dc.event_groups_qs().filter(pk=group_id).first()
    try:
        days = {date.fromisoformat(d) for d in day_isos or []}
    except ValueError:
        return None, 'bad_days'
    return application_pool.submit_request(user, group, days, comment, source='bot')


def cancel_pool_request(user_id: int, request_id: int) -> bool:
    close_old_connections()
    user = get_user(user_id)
    request = dc.pool_requests_qs().filter(pk=request_id, user_id=user_id).first()
    return application_pool.cancel_request(user, request)


def pool_request_title(user_id: int, request_id: int) -> str:
    """Название мероприятия своей заявки в пул (для текста об отмене)."""
    close_old_connections()
    request = dc.pool_requests_qs().filter(pk=request_id, user_id=user_id).select_related('event_group').first()
    return request.event_group.title if request else ''
