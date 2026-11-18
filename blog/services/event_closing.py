"""Завершение позиций (REQ-EVT-003): одна позиция — для `event_close`, пачкой — для
«Закрыть всё мероприятие». Достижения и пересчёт — тут, чтобы обе вьюхи вели себя одинаково."""
from django.core.exceptions import PermissionDenied

from data_base import data_controller as dc
from blog.services.applications import event_closing_checklist
from blog.services.roles import has_manager_access


def finish_position(event, people_helped: int, operator) -> None:
    """Завершить позицию: статус, лог, достижения «был на меро», пересчёт участникам с явкой."""
    from blog.services.achievements import grant_event_participants, recalc_user_achievements
    dc.mark_event_finished(event, people_helped, operator)
    grant_event_participants(event, granted_by=operator)
    for uid in dc.participations_qs().filter(
        event_day__event=event, status='attended'
    ).values_list('user_id', flat=True).distinct():
        user = dc.get_user_by_id(uid)
        if user:
            recalc_user_achievements(user)


def unfinished_positions(group) -> list:
    """Незавершённые позиции мероприятия с чеклистом: [{'event', 'checklist'}]."""
    events = dc.events_qs().filter(event_group=group).exclude(event_status='finished').order_by('title')
    return [{'event': e, 'checklist': event_closing_checklist(e)} for e in events]


def close_group_positions(operator, group, people_helped_by_event: dict) -> dict:
    """Завершить все готовые позиции с числом people_helped; остальные пропустить.

    people_helped_by_event — {event_id: строка из формы}; пусто → берётся уже сохранённое.
    Возвращает {'finished': [названия], 'skipped': [(название, причина)]}."""
    if not has_manager_access(operator):
        raise PermissionDenied('Завершать мероприятие может менеджер.')
    finished, skipped = [], []
    for row in unfinished_positions(group):
        event, checklist = row['event'], row['checklist']
        if not checklist['ready']:
            skipped.append((event.title, 'не готова'))
            continue
        raw = str(people_helped_by_event.get(event.pk, '')).strip()
        if raw.isdigit():
            value = int(raw)
        elif not raw and event.people_helped is not None:
            value = event.people_helped
        else:
            skipped.append((event.title, 'не указано, скольким помогли'))
            continue
        finish_position(event, value, operator)
        finished.append(event.title)
    return {'finished': finished, 'skipped': skipped}
