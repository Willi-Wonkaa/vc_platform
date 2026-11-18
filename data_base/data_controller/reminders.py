"""Доступ к данным: напоминания о сменах (`ShiftReminder`) и согласия на обработку
ПД (`UserConsent`). Правила (когда и кому слать, текст) — blog/services/shift_reminders.py
и blog/services/consents.py."""
from blog.models import ApplicationShiftDecision, EventShift, EventStaff, ShiftReminder, UserConsent

from ._base import logger, actor


def approved_shift_decisions_starting_between(start_from, start_to):
    """Одобренные решения по сменам, которые начинаются в (start_from, start_to],
    с пользователем, сменой и позицией — для рассылки напоминаний."""
    return list(
        ApplicationShiftDecision.objects
        .filter(status='approved', application__user__isnull=False,
                shift__start_time__gt=start_from, shift__start_time__lte=start_to)
        .exclude(shift__event__event_group__archived_at__isnull=False)  # удалённое в архив — без напоминаний
        .select_related('application__user', 'shift__event', 'shift__location')
    )


def team_lead_shifts_starting_between(start_from, start_to):
    """[(тим-лидер функции, смена)] для смен, начинающихся в (start_from, start_to] —
    им перед сменой уходит ссылка на сканер QR."""
    shifts = list(EventShift.objects.filter(start_time__gt=start_from, start_time__lte=start_to)
                  .exclude(event__event_group__archived_at__isnull=False)
                  .select_related('event', 'location', 'event__location'))
    staff = EventStaff.objects.filter(event_id__in={s.event_id for s in shifts}, staff_role='team_lead',
                                      user__isnull=False).select_related('user')
    leads = {}
    for row in staff:
        leads.setdefault(row.event_id, []).append(row.user)
    return [(user, shift) for shift in shifts for user in leads.get(shift.event_id, [])]


def shift_reminder_kinds(user, shift) -> set:
    return set(ShiftReminder.objects.filter(user=user, shift=shift).values_list('kind', flat=True))


def create_shift_reminder(user, shift, kind: str, sent: bool = True) -> ShiftReminder:
    reminder, created = ShiftReminder.objects.get_or_create(
        user=user, shift=shift, kind=kind, defaults={'sent': sent},
    )
    if created:
        logger.info('INSERT shift_reminders: %s shift=%s kind=%s sent=%s', actor(user), shift.id, kind, sent)
    return reminder


def create_user_consent(user, source: str, document_url: str) -> UserConsent:
    consent, created = UserConsent.objects.get_or_create(
        user=user, source=source, document_url=document_url,
    )
    if created:
        logger.info('INSERT user_consents: %s source=%s', actor(user), source)
    return consent


def birthday_notice_exists(user, year, kind):
    from blog.models import BirthdayNotice
    return BirthdayNotice.objects.filter(user=user, year=year, kind=kind).exists()


def create_birthday_notice(user, year, kind):
    from blog.models import BirthdayNotice
    row, created = BirthdayNotice.objects.get_or_create(user=user, year=year, kind=kind)
    if created:
        logger.info('INSERT birthday_notices: user=%s year=%s kind=%s', user.pk, year, kind)
    return created


def create_dobro_hours_notice(user, event):
    """Отметить, что о часах на Добро.ру по позиции написали. True — отметка новая (слать)."""
    from blog.models import DobroHoursNotice
    row, created = DobroHoursNotice.objects.get_or_create(user=user, event=event)
    if created:
        logger.info('INSERT dobro_hours_notices: user=%s event=%s', user.pk, event.pk)
    return created


def save_dobro_hours_logged(event, logged, operator):
    """Флаг «часы на Добро.ру выставлены» у позиции."""
    event.dobro_ru_hours_logged = logged
    event.dobro_ru_logged_by = operator if logged else None
    event.save(update_fields=['dobro_ru_hours_logged', 'dobro_ru_logged_by'])
    logger.info('UPDATE events: dobro_ru_hours_logged=%s event=%s by=%s', logged, event.pk, actor(operator))
