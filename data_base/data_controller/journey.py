"""Доступ к данным: граф пользовательских путей (REQ-STAT-002). Техническая аналитика —
изменения построчно в vc.db не логируются."""
from django.db import transaction
from django.db.models import F

from blog.models import InteractionLog, JourneyCursor, JourneyEdgeDay, JourneyStep, User


def interactions_since(last_id, limit=5000):
    return list(InteractionLog.objects.filter(pk__gt=last_id).select_related('user').order_by('pk')[:limit])


def get_journey_cursor() -> int:
    row = JourneyCursor.objects.first()
    return row.last_log_id if row else 0


def set_journey_cursor(last_id: int):
    row = JourneyCursor.objects.first()
    if row is None:
        JourneyCursor.objects.create(last_log_id=last_id)
    else:
        JourneyCursor.objects.filter(pk=row.pk).update(last_log_id=last_id)


def last_journey_step(ident):
    return JourneyStep.objects.filter(ident=ident).order_by('-at', '-pk').first()


def create_journey_steps(rows):
    return JourneyStep.objects.bulk_create([JourneyStep(**r) for r in rows])


def add_journey_edge(day, role, from_source, from_step, to_source, to_step, n=1):
    key = dict(day=day, role=role, from_source=from_source, from_step=from_step,
               to_source=to_source, to_step=to_step)
    row, created = JourneyEdgeDay.objects.get_or_create(**key, defaults={'count': n})
    if not created:
        JourneyEdgeDay.objects.filter(pk=row.pk).update(count=F('count') + n)


def journey_edges_qs():
    return JourneyEdgeDay.objects.all()


def journey_steps_qs():
    return JourneyStep.objects.all()


def journey_atomic():
    return transaction.atomic()


def user_by_pk(pk):
    return User.objects.filter(pk=pk).first()
