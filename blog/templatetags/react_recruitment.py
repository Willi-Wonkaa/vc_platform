"""Отображение решений, явки и выдачи по сменам без изменения серверных операций."""

from django.middleware.csrf import get_token
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_num, tg_username


def _attendance(row: dict, group_id: int | None, shift, editable: bool) -> dict | None:
    participation = row['participation']
    if not participation:
        return None
    args = [participation.pk]
    return {
        'id': participation.pk, 'userId': participation.user_id, 'status': participation.status,
        'statusLabel': participation.get_status_display(), 'hours': float(participation.hours),
        'hoursLabel': fmt_num(participation.hours), 'groupId': group_id,
        'badge': row['badge'], 'meal': row['meal'],
        'meals': [{'id': cell['slot']['id'], 'title': cell['slot']['title'], 'checked': cell['checked']}
                  for cell in row['meal_cells']],
        'handoutUrl': reverse('participation_handout', args=args) if editable else '',
        'statusUrl': reverse('participation_set_status', args=args) if editable else '',
        'hoursUrl': reverse('participation_set_hours', args=args) if editable else '',
        'starUrl': reverse('participation_star', args=args) if editable else '',
        'starred': row['starred'], 'shiftTime': date(shift.start_time, 'd.m.Y H:i'),
    }


def _row(row: dict, event, shift, editable: bool) -> dict:
    decision = row['decision']
    application = decision.application
    name = [application.first_name, application.last_name]
    if application.user_id:
        name.append(application.middle_name)
    return {
        'id': decision.pk, 'status': decision.status, 'firstName': application.first_name,
        'name': ' '.join(filter(None, name)), 'sortName': f'{application.last_name or ""} {application.first_name}',
        'profileUrl': reverse('profile_detail', args=[application.user_id]) if application.user_id else '',
        'telegram': tg_username(application.telegram_username), 'sortTelegram': application.telegram_username or '',
        'phone': application.phone or (application.user.email if application.user_id else '') or '—',
        'sortPhone': application.phone or '', 'age': row['age'], 'stars': row['stars'], 'starsLabel': row['stars_str'],
        'autoRejectReason': application.auto_reject_reason, 'overlap': row['overlap_note'],
        'autoReserved': bool(decision.auto_reserved_by_id), 'role': decision.role or '',
        'decisionUrl': reverse('application_shift_process', args=[application.pk, shift.pk]) if editable else '',
        'roleUrl': reverse('shift_decision_role', args=[decision.pk]) if editable else '',
        'attendance': _attendance(row, event.event_group_id, shift, editable),
    }


def _shift(entry: dict, event, editable: bool) -> dict:
    shift = entry['shift']
    args = [event.pk, shift.pk]
    presence = entry['presence']
    roles = entry['role_stats']
    return {
        'id': shift.pk, 'day': date(shift.day, 'd.m.y'), 'shortDay': date(shift.day, 'd.m'),
        'approved': entry['approved_count'], 'needed': entry['needed'], 'remaining': entry['remaining'],
        'pending': entry['pending_count'], 'reserve': entry['reserve_count'], 'mealCount': len(entry['meal_slots']),
        'presence': {key: presence[key] for key in ('expected', 'arrived', 'unmarked', 'excused', 'absent', 'ate')},
        'roles': [{key: role[key] for key in ('role', 'have', 'plan')} for role in roles['roles']],
        'withoutRole': roles['without'], 'confirmed': shift.attendance_confirmed,
        'mealUrl': reverse('shift_meal_slots', args=args) if editable else '',
        'confirmUrl': reverse('shift_toggle_attendance_confirmed', args=args)
        if editable and shift.compute_status() == 'passed' else '',
        'notifyUrl': reverse('shift_reserve_notify', args=[shift.pk]) if editable and entry['reserve_count'] else '',
        'approveAllUrl': reverse('shift_applications_approve_all', args=args) if editable and entry['pending_count'] else '',
        'rows': [_row(row, event, shift, editable) for row in entry['rows']],
    }


def recruitment(context) -> dict:
    """Поля таблицы, доступной вьюхой команде позиции; URL действий только при праве редактировать."""
    event = context['event']
    editable = context['can_edit_applications']
    return {
        'approved': context['approved_count'], 'needed': context['needed'], 'remaining': context['remaining'],
        'pending': context['pending_count'], 'roles': list(context['role_options']) if editable else [],
        'csrfToken': get_token(context['request']) if editable else '',
        'addUrl': reverse('application_manual_create') + f'?event={event.pk}' if editable else '',
        'importUrl': reverse('import_preview') + f'?event={event.pk}' if editable else '',
        'approveAllUrl': reverse('event_application_process_all', args=[event.pk])
        if editable and context['pending_count'] else '',
        'shifts': [_shift(entry, event, editable) for entry in context['shifts_with_recruitment']],
    }
