"""Пул заявок на мероприятие (REQ-APP-003/004): CRUD заявок в пул и их дней.

Правила подачи, права и «Забрать» — в `blog/services/application_pool.py`; здесь только
чтение/запись с аудитом в `vc.db`.
"""
from django.utils import timezone

from blog.models import ApplicationPoolDay, ApplicationPoolRequest, EventShift
from ._base import logger, actor


def pool_requests_qs():
    """Заявки в пул с людьми и днями."""
    return ApplicationPoolRequest.objects.select_related('user', 'event_group').prefetch_related(
        'days__taken_by', 'days__taken_event')


def pool_days_qs():
    return ApplicationPoolDay.objects.select_related(
        'request__user', 'taken_by', 'taken_event', 'application')


def get_pool_day(day_id):
    return pool_days_qs().filter(pk=day_id).first()


def get_active_pool_request(user_id, group_id):
    return pool_requests_qs().filter(user_id=user_id, event_group_id=group_id, status='active').first()


def pool_open_shifts_qs(group_id, today):
    """Будущие смены с открытым набором в опубликованных позициях мероприятия
    (`group_id=None` — всех мероприятий, где позиция входит в мероприятие)."""
    qs = EventShift.objects.filter(
        event__published_at__isnull=False, event__event_status__in=['upcoming', 'ongoing'],
        recruit_status='open', day__gte=today,
    ).select_related('event__event_group')
    if group_id is None:
        return qs.filter(event__event_group__isnull=False, event__event_group__archived_at__isnull=True)
    return qs.filter(event__event_group_id=group_id)


def save_pool_request(user, group, days, comment, source, operator=None):
    """Создать активную заявку в пул или обновить существующую: дни заменяются, уже
    забранные дни сохраняются. Возвращает (request, created)."""
    request = ApplicationPoolRequest.objects.filter(user=user, event_group=group, status='active').first()
    created = request is None
    if created:
        request = ApplicationPoolRequest.objects.create(
            user=user, event_group=group, comment=comment, source=source)
    else:
        request.comment = comment
        request.source = source
        request.save(update_fields=['comment', 'source', 'updated_at'])
    wanted = set(days)
    for day in list(request.days.all()):
        if day.day not in wanted and day.taken_at is None:
            day.delete()
    have = set(request.days.values_list('day', flat=True))
    for day in sorted(wanted - have):
        ApplicationPoolDay.objects.create(request=request, day=day)
    logger.info('%s application_pool_requests: request=%s group=%s days=%s source=%s by=%s',
                'INSERT' if created else 'UPDATE', request.pk, group.pk,
                sorted(d.isoformat() for d in wanted), source, actor(operator or user))
    return request, created


def cancel_pool_request(request, operator=None):
    """Отмена: незабранные дни удаляются, заявка — в статус «отменена»."""
    request.days.filter(taken_at__isnull=True).delete()
    request.status = 'cancelled'
    request.cancelled_at = timezone.now()
    request.save(update_fields=['status', 'cancelled_at', 'updated_at'])
    logger.info('UPDATE application_pool_requests: request=%s cancelled by=%s', request.pk,
                actor(operator or request.user))
    return request


def mark_pool_day_taken(day, taken_by, event, application):
    day.taken_by = taken_by
    day.taken_event = event
    day.taken_at = timezone.now()
    day.application = application
    day.save(update_fields=['taken_by', 'taken_event', 'taken_at', 'application'])
    logger.info('UPDATE application_pool_days: day=%s taken event=%s application=%s by=%s',
                day.pk, event.pk, application.pk, actor(taken_by))
    return day


def release_pool_day(day, operator=None):
    day.taken_by = day.taken_event = day.application = day.taken_at = None
    day.save(update_fields=['taken_by', 'taken_event', 'application', 'taken_at'])
    logger.info('UPDATE application_pool_days: day=%s returned to pool by=%s', day.pk, actor(operator))
    return day
