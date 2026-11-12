"""Удаление мероприятия менеджером — через архив на сутки (решение 2026-11-12).

«Удалить» переносит мероприятие в архив: оно и его позиции пропадают из всех списков,
бота, рассылок и напоминаний (менеджеры моделей `EventGroup.objects`/`Event.objects`
не видят архивное), но данные не трогаются. В «Настройки → Архив мероприятий»
менеджер может вернуть его. Через ARCHIVE_TTL архив очищается окончательно
(`purge_expired`: фоновый цикл бота, команда `purge_event_archive`, открытие архива).
"""
from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger, actor
from blog.services.roles import has_manager_access

logger = get_web_logger(__name__)

ARCHIVE_TTL = timedelta(hours=24)


def _manager(operator):
    if not has_manager_access(operator):
        raise PermissionDenied('Удалять мероприятия может только менеджер.')


def purge_at(group):
    return group.archived_at + ARCHIVE_TTL


def archive_event_group(operator, group):
    _manager(operator)
    dc.set_event_group_archived(group, timezone.now(), operator)
    logger.info('Мероприятие в архиве: group=%s %r by=%s', group.pk, group.title, actor(operator))


def restore_event_group(operator, group):
    _manager(operator)
    dc.set_event_group_archived(group, None, operator)
    logger.info('Мероприятие возвращено из архива: group=%s %r by=%s', group.pk, group.title, actor(operator))


def archived_groups():
    return [{'group': g, 'purge_at': purge_at(g)} for g in dc.archived_event_groups_qs().select_related('archived_by')]


@transaction.atomic
def purge_expired(now=None) -> int:
    """Окончательно удалить мероприятия, пролежавшие в архиве дольше ARCHIVE_TTL."""
    now = now or timezone.now()
    expired = list(dc.archived_event_groups_qs().filter(archived_at__lte=now - ARCHIVE_TTL))
    from blog.services.stats import recalc_user_aggregates
    for group in expired:
        user_ids = dc.archived_group_participant_ids(group)
        dc.delete_event_group_completely(group)
        for user in dc.users_qs().filter(id__in=user_ids):
            recalc_user_aggregates(user)
    return len(expired)
