"""Штаб на день мероприятия (REQ-ROLE-002): назначение менеджером и проверка.

Штаб — «надстройка над тимлидом»: в свой день видит все позиции и набор мероприятия,
сканирует QR (обеды, значки), получает запросы чек-ина волонтёров. Не обрабатывает заявки
и не правит мероприятие. В другие дни — права своей обычной роли.
"""
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from data_base import data_controller as dc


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


def is_hq(user, group_id, day=None) -> bool:
    if not user or not getattr(user, 'is_authenticated', False) or not group_id:
        return False
    return dc.hq_qs().filter(user=user, event_group_id=group_id, day=day or timezone.localdate()).exists()


def is_hq_today_anywhere(user) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    return dc.hq_qs().filter(user=user, day=timezone.localdate()).exists()


def hq_users(group_id, day):
    return [row.user for row in dc.hq_qs().filter(event_group_id=group_id, day=day).select_related('user')]


def group_hq(group):
    """[(day, [users])] для страницы мероприятия, по датам."""
    out = {}
    for row in dc.hq_qs().filter(event_group=group).select_related('user').order_by('day', 'user__last_name'):
        out.setdefault(row.day, []).append(row.user)
    return sorted(out.items())
