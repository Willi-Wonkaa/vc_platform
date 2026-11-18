"""Доступ к данным: штаб на день мероприятия (`EventDayStaff`, REQ-ROLE-002)."""
from blog.models import EventDayStaff
from ._base import logger, actor


def hq_qs():
    return EventDayStaff.objects.all()


def create_hq(group, day, user, assigned_by):
    row, created = EventDayStaff.objects.get_or_create(
        event_group=group, day=day, user=user, defaults={'assigned_by': assigned_by})
    if created:
        logger.info('INSERT event_day_staff: group=%s day=%s %s by=%s', group.pk, day, actor(user), actor(assigned_by))
    return row


def delete_hq(group, day, user, operator):
    n, _ = EventDayStaff.objects.filter(event_group=group, day=day, user=user).delete()
    if n:
        logger.info('DELETE event_day_staff: group=%s day=%s %s by=%s', group.pk, day, actor(user), actor(operator))
    return bool(n)
