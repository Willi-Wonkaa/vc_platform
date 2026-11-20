"""Доступ к данным: граф пользовательских путей (REQ-STAT-002/003). Техническая аналитика —
изменения построчно в vc.db не логируются."""
from django.db import transaction
from django.db.models import Q

from blog.models import InteractionLog, JourneyCursor, JourneyStep, User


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


def journey_steps_without_role(limit=5000):
    """Шаги, сохранённые до миграции 0088 без роли: (user_id, [pk…]) по людям."""
    rows = JourneyStep.objects.filter(role='').values_list('pk', 'user_id')[:limit]
    by_user = {}
    for pk, uid in rows:
        by_user.setdefault(uid, []).append(pk)
    return by_user


def set_journey_steps_role(pks, role):
    return JourneyStep.objects.filter(pk__in=pks).update(role=role)


def journey_steps_rows(date_from, date_to, roles=(), limit=200000):
    """REQ-STAT-003: последние `limit` шагов за период (даты включительно), новые первыми:
    кортежи (ident, source, step, at). Пустой `roles` — все роли."""
    qs = JourneyStep.objects.filter(at__date__gte=date_from, at__date__lte=date_to)
    if roles:
        qs = qs.filter(role__in=list(roles))
    return list(qs.order_by('-at', '-pk').values_list('ident', 'source', 'step', 'at')[:limit])


def person_journey_steps(user_id, date_from, date_to, limit=500):
    """Шаги одного человека за период по времени (профиль или его ident 'u<id>')."""
    qs = JourneyStep.objects.filter(Q(user_id=user_id) | Q(ident=f'u{user_id}'),
                                    at__date__gte=date_from, at__date__lte=date_to)
    return list(qs.order_by('at', 'pk')[:limit])


def journey_atomic():
    return transaction.atomic()


def user_by_pk(pk):
    return User.objects.filter(pk=pk).first()
