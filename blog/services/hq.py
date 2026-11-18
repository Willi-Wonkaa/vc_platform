"""Штаб на день мероприятия (REQ-ROLE-002): назначение менеджером и проверка.

Штаб — «надстройка над тимлидом»: в свой день видит все позиции и набор мероприятия,
сканирует QR (обеды, значки), получает запросы чек-ина волонтёров. Не обрабатывает заявки
и не правит мероприятие. В другие дни — права своей обычной роли.
"""
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from data_base import data_controller as dc

# Функция «штаб» (EventCategory kind='function'): её участники — штаб в дни своих смен (REQ-ROLE-004).
HQ_FUNCTION = 'Реализация волонтёрской программы и организация работы волонтёров'


def assign(group, day, user, operator):
    from blog.services.roles import has_manager_access
    if not has_manager_access(operator):
        raise PermissionDenied('Назначать штаб может менеджер.')
    return dc.create_hq(group, day, user, operator)


def revoke(group, day, user, operator):
    from blog.services.roles import has_manager_access
    if not has_manager_access(operator):
        raise PermissionDenied('Снимать штаб может менеджер.')
    return dc.delete_hq(group, day, user, operator)


def _function_positions(group_id=None):
    """Позиции (Event) с функцией HQ_FUNCTION (опционально — только группы)."""
    qs = dc.events_qs().filter(category_map__category__kind='function', category_map__category__name=HQ_FUNCTION)
    return qs.filter(event_group_id=group_id) if group_id else qs


def _auto_user_ids(group_id, day):
    """Штаб «по функции» (REQ-ROLE-004): участники смен дня функции HQ + тимлиды таких позиций со сменой в день."""
    positions = _function_positions(group_id).filter(shifts__day=day)
    by_part = dc.participations_qs().filter(event_day__day=day, event_day__event__in=_function_positions(group_id))
    by_tl = dc.event_staff_qs().filter(staff_role='team_lead', event__in=positions)
    return set(by_part.values_list('user_id', flat=True)) | set(by_tl.values_list('user_id', flat=True))


def is_hq(user, group_id, day=None) -> bool:
    if not user or not getattr(user, 'is_authenticated', False) or not group_id:
        return False
    day = day or timezone.localdate()
    if dc.hq_qs().filter(user=user, event_group_id=group_id, day=day).exists():
        return True
    return user.pk in _auto_user_ids(group_id, day)


def is_hq_today_anywhere(user) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    today = timezone.localdate()
    if dc.hq_qs().filter(user=user, day=today).exists():
        return True
    in_function = _function_positions()
    return (dc.participations_qs().filter(user=user, event_day__day=today, event_day__event__in=in_function).exists()
            or dc.event_staff_qs().filter(user=user, staff_role='team_lead', event__in=in_function.filter(shifts__day=today)).exists())


def hq_users(group_id, day):
    """Весь штаб дня: назначенные вручную + по функции, без дублей."""
    assigned = [row.user for row in dc.hq_qs().filter(event_group_id=group_id, day=day).select_related('user')]
    seen = {u.pk for u in assigned}
    extra = dc.users_qs().filter(pk__in=_auto_user_ids(group_id, day) - seen)
    return assigned + list(extra)


def group_hq(group):
    """[(day, [users])] назначенных вручную — для страницы мероприятия, по датам."""
    out = {}
    for row in dc.hq_qs().filter(event_group=group).select_related('user').order_by('day', 'user__last_name'):
        out.setdefault(row.day, []).append(row.user)
    return sorted(out.items())


def group_hq_by_function(group):
    """{day: [users]} штаб «по функции» (REQ-ROLE-004) по дням смен позиций функции HQ."""
    days = set(dc.event_shifts_qs().filter(event__in=_function_positions(group.pk)).values_list('day', flat=True))
    out = {}
    for day in sorted(days):
        ids = _auto_user_ids(group.pk, day)
        if ids:
            out[day] = list(dc.users_qs().filter(pk__in=ids).order_by('last_name', 'first_name'))
    return out
