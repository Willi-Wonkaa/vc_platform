"""Тонкий доступ к мероприятиям верхнего уровня; позиции остаются в events.py."""
from blog.models import EventGroup
from ._base import logger, actor


def event_groups_qs():
    """Ленивый queryset мероприятий для форм, списков и сводок."""
    return EventGroup.objects.all()


def save_event_group(group, managers, assigned_by=None):
    """Сохранить название мероприятия и выбранных менеджеров без изменения их ролей."""
    group.save()
    group.managers.set(managers)
    logger.info('SAVE event_groups: group=%s managers=%s by=%s', group.pk, [user.pk for user in managers], actor(assigned_by))
    return group


# --- Архив мероприятий (удаление менеджером = архив на сутки) ---
def archived_event_groups_qs():
    from blog.models import EventGroup as _EventGroup
    return _EventGroup.all_objects.filter(archived_at__isnull=False).order_by('-archived_at')


def get_archived_event_group(pk):
    from blog.models import EventGroup as _EventGroup
    return _EventGroup.all_objects.filter(pk=pk, archived_at__isnull=False).first()


def set_event_group_archived(group, archived_at, operator=None):
    """archived_at=None — вернуть из архива."""
    from blog.models import EventGroup as _EventGroup
    _EventGroup.all_objects.filter(pk=group.pk).update(
        archived_at=archived_at, archived_by=operator if archived_at else None)
    logger.info('UPDATE event_groups: group=%s archived_at=%s by=%s', group.pk, archived_at, actor(operator))


def archived_group_participant_ids(group):
    from blog.models import Participation
    return list(Participation.objects.filter(event_day__event__event_group_id=group.pk)
                .values_list('user_id', flat=True).distinct())


def delete_event_group_completely(group):
    """Окончательное удаление: позиции (каскадом смены, заявки, явка), затем мероприятие."""
    from blog.models import Event as _Event, EventGroup as _EventGroup
    title = group.title
    from .legacy_migration import release_group_migration
    release_group_migration(group.pk)
    _Event.all_objects.filter(event_group_id=group.pk).delete()
    _EventGroup.all_objects.filter(pk=group.pk).delete()
    logger.info('DELETE event_groups: group=%s title=%r (истёк срок архива)', group.pk, title)
