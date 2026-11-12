"""«Открыть набор на всё мероприятие» (решение 2026-11-13): одна кнопка вместо
прокликивания каждой смены. Публикует все функции мероприятия (кроме завершённых) и
открывает набор на все будущие смены, кроме уже укомплектованных (одобренных на смене
не меньше, чем нужно) — чтобы не набрать лишних людей."""
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from data_base import data_controller as dc
from blog.services.roles import has_manager_access


@transaction.atomic
def open_group_recruitment(operator, group) -> dict:
    if not has_manager_access(operator):
        raise PermissionDenied('Открывать набор на всё мероприятие может менеджер.')
    events = list(dc.events_qs().filter(event_group=group).exclude(event_status='finished'))
    to_publish = [e.pk for e in events if not e.published_at]
    shifts = (dc.event_shifts_qs().filter(event__in=events, day__gte=timezone.localdate())
              .exclude(recruit_status='open')
              .annotate(approved=Count('application_decisions', filter=Q(application_decisions__status='approved'))))
    to_open = [s.pk for s in shifts if not (s.volunteer_needed and s.approved >= s.volunteer_needed)]
    dc.publish_events(to_publish, operator)
    dc.open_shifts_recruitment(to_open, operator)
    return {'published': len(to_publish), 'opened': len(to_open)}
