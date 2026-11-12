"""Пересекающиеся по времени смены одного человека в разных функциях (решение 2026-11-13).

Подать заявки на пересекающиеся смены можно (бот предупреждает), но работать человек
может только на одной:
- одобрили на смену → его пересекающиеся заявки «на рассмотрении» автоматически уходят
  в резерв (`ApplicationShiftDecision.auto_reserved_by` = одобренное решение);
- эту смену потом сняли в резерв или человек от неё отказался → автоматически ушедшие в
  резерв возвращаются в «на рассмотрении»; переведённые в резерв тим-лидером вручную
  (без auto_reserved_by) не трогаем;
- тим-лидер видит в таблице набора пометку о других заявках человека на это же время.
Сообщений в бот при этих переходах нет (о резерве пишет только тим-лидер кнопкой).
"""
from django.utils import timezone

from data_base import data_controller as dc

STATUS_LABELS = {'new': 'на рассмотрении', 'approved': 'принят(а)', 'rejected': 'в резерве'}


def overlapping_decisions(decision) -> list:
    """Другие активные решения того же человека на смены, пересекающиеся по времени."""
    application = decision.application
    if not application.user_id:
        return []
    shift = decision.shift
    return dc.user_overlapping_decisions(application.user_id, shift.start_time, shift.end_time,
                                         exclude_decision_id=decision.pk)


def reserve_overlapping_on_approve(decision, operator=None) -> int:
    """Одобрили — пересекающиеся «на рассмотрении» уходят в резерв автоматически."""
    moved = 0
    for other in overlapping_decisions(decision):
        if other.status == 'new':
            dc.set_auto_reserved(other, decision, operator)
            moved += 1
    return moved


def release_auto_reserved(decision, operator=None) -> int:
    """Смену сняли/отменили — вернуть то, что из-за неё ушло в резерв автоматически."""
    return dc.release_auto_reserved_by(decision, operator)


def user_overlapping_shifts(user, shifts) -> list:
    """Для бота перед подачей: активные смены человека, пересекающиеся с выбранными."""
    found = []
    for shift in shifts:
        for other in dc.user_overlapping_decisions(user.pk, shift.start_time, shift.end_time):
            if other.shift_id != shift.pk and other.shift_id not in {f.shift_id for f in found}:
                found.append(other)
    return found


def describe(decision) -> str:
    shift = decision.shift
    event = shift.event
    group = event.event_group.title if event.event_group_id else ''
    title = f'{group} · {event.title}' if group and group != event.title else event.title
    start, end = timezone.localtime(shift.start_time), timezone.localtime(shift.end_time)
    return f'{title} ({shift.day:%d.%m} {start:%H:%M}–{end:%H:%M}, {STATUS_LABELS.get(decision.status, decision.status)})'


def overlap_notes(decisions) -> dict:
    """{id решения: «Также подал(а) на это время: …»} — пометка для тим-лидера."""
    notes = {}
    for decision in decisions:
        others = overlapping_decisions(decision)
        if others:
            notes[decision.pk] = 'Также подал(а) на это время: ' + '; '.join(describe(o) for o in others)
    return notes
