"""Шапка позиции и смены из существующего контекста страницы мероприятия."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import date, time
from django.urls import reverse

from blog.services.formatting import fmt_num
from blog.templatetags.custom_tags import event_date_range, event_status_pill, has_open_shift


def _toolbar(event, context) -> dict | None:
    if not context.get('is_manager'):
        return None
    args = [event.pk]
    finished = context['is_finished']
    checklist = context.get('closing_checklist')
    return {
        'publishUrl': reverse('event_publish', args=args) if not event.published_at and not finished else '',
        'broadcastUrl': reverse('event_broadcast', args=args) if event.published_at and not finished else '',
        'broadcastAt': date(event.broadcast_sent_at, 'd.m.Y H:i'),
        'shareUrl': context['share_url'] if event.published_at else '',
        'editUrl': reverse('event_edit', args=args) if not finished else '',
        'reopenUrl': reverse('event_reopen', args=args) if finished else '',
        'reportUrl': reverse('report_event_pdf', args=args),
        'closeUrl': reverse('event_close', args=args) if checklist else '',
        'canClose': bool(checklist and checklist['ready']),
        'deleteUrl': reverse('event_delete', args=args),
    }


def position_header(context) -> dict:
    """Повторяет видимость действий, которую вьюха уже определила для шаблона."""
    event = context['event']
    group = event.event_group
    apply = None
    if context['has_open_recruitment'] and not context['is_finished']:
        application = context.get('my_active_application')
        apply = {
            'url': reverse('application_edit', args=[application.pk]) if application else
            reverse('application_create') + f'?event={event.pk}',
            'mine': bool(application), 'open': has_open_shift(context['shifts']),
        }
    toolbar = _toolbar(event, context)
    sheet = getattr(group, 'sheet_link', None) if group else None
    return {
        'title': event.title, 'finished': context['is_finished'], 'eventsUrl': reverse('event_list'),
        'group': {
            'title': group.title, 'url': reverse('event_group_detail', args=[group.pk]),
            'sheetUrl': sheet.google_url if sheet else '',
        } if group else None,
        'toolbar': toolbar, 'apply': apply,
        'downloadUrl': reverse('position_roster_export', args=[event.pk]) if context['can_manage_applications'] else '',
        'csrfToken': get_token(context['request']) if toolbar else '',
    }


def _shift_row(shift, *, event, view_staff: bool, edit_staff: bool, edit_shift: bool, can_delete: bool) -> dict:
    ids = [event.pk, shift.pk]
    day = date(shift.day, 'd.m')
    legacy = getattr(shift, 'legacy_source', None)
    return {
        'id': shift.pk, 'shiftStatus': shift.compute_status(), 'day': date(shift.day, 'd.m.y'),
        'sortDay': date(shift.day, 'Y-m-d'), 'smallDate': day,
        'start': 'не указано' if shift.time_unknown else time(shift.start_time, 'H:i'),
        'end': 'не указано' if shift.time_unknown else time(shift.end_time, 'H:i'),
        'sortStart': date(shift.start_time, 'U'), 'sortEnd': date(shift.end_time, 'U'),
        'dateUnknown': shift.date_unknown,
        'legacyHeader': legacy.source_header if legacy else '',
        'location': shift.location.name if shift.location else '', 'recruit': shift.recruit_status,
        'toggleUrl': reverse('shift_toggle_recruit', args=ids) if edit_staff else '',
        'staff': {
            'needed': shift.volunteer_needed, 'chatUrl': shift.chat_link, 'hasGroupChat': bool(event.chat_link),
            'chatEditUrl': reverse('shift_chat_link', args=ids) if edit_staff else '',
        } if view_staff else None,
        'editUrl': reverse('event_shift_edit', args=ids) if edit_shift else '',
        'deleteUrl': reverse('event_shift_delete', args=ids) if can_delete else '',
    }


def position_shifts(context) -> dict:
    """Контакты смены и действия доступны в JSON по тем же условиям, что и в таблице."""
    event = context['event']
    shifts = context['shifts']
    edit_shift = bool(context.get('is_manager') and not context['is_finished'])
    edit_staff = context['can_edit_applications']
    view_staff = context['can_view_applications']
    return {
        'title': event.title, 'viewStaff': view_staff,
        'addUrl': reverse('event_shift_add', args=[event.pk]) if edit_shift else '',
        'csrfToken': get_token(context['request']) if edit_shift or edit_staff else '',
        'rows': [_shift_row(shift, event=event, view_staff=view_staff, edit_staff=edit_staff,
                            edit_shift=edit_shift, can_delete=edit_shift and len(shifts) > 1) for shift in shifts],
    }


def _position_staff(event) -> dict:
    shifts = []
    for row in event.shift_rows:
        shift = row['shift']
        day = date(shift.day, 'd.m')
        start, end = time(shift.start_time, 'H:i'), time(shift.end_time, 'H:i')
        shifts.append({
            'id': shift.pk, 'date': f'{day} {start}–{end}', 'day': day, 'status': row['status'],
            'recruit': {
                'open': row['recruit_status'] == 'open', 'percent': row['recruit_percent'],
                'displayPercent': fmt_num(row['recruit_percent']), 'approved': row['approved'], 'needed': row['needed'],
            },
            'applications': {
                'percent': row['applications_percent'], 'displayPercent': fmt_num(row['applications_percent']),
                'approved': row['applications_processed'], 'needed': row['applications_total'],
            },
            'chatUrl': shift.chat_link,
            'chatEditUrl': reverse('shift_chat_link', args=[event.pk, shift.pk]) if event.can_edit_chats else '',
        })
    return {
        'shifts': shifts, 'hasGroupChat': bool(event.chat_link),
        'leads': event.team_leads_list, 'sortLeads': event.team_leads_str, 'manager': event.responsible_manager,
        'recruitPercent': getattr(event, 'recruit_percent', None),
        'dobro': {'type': event.dobro_ru_link_kind, 'tone': event.dobro_class, 'label': event.dobro_caption,
                  'symbol': event.dobro_symbol, 'index': event.dobro_index},
    }


def group_positions(context) -> dict:
    """Строки таблицы функций с разными столбцами для волонтёра и команды мероприятия."""
    staff_view = context['manager_view']
    rows = []
    for event in context['events']:
        function = event.function
        label = function.name if function else event.title
        location = event.location.name if event.location else ''
        organization = event.organization.name if event.organization else ''
        status = event.compute_status()
        search_extra = event.team_leads_str if staff_view else location
        rows.append({
            'id': event.pk, 'href': reverse('event_detail', args=[event.pk]), 'label': label,
            'subtitle': event.title if function and event.title != label else '',
            'tone': event.function_tone if function else '', 'sortDate': date(event.first_day, 'Y-m-d'),
            'searchText': f'{label} {event.title} {search_extra} {organization}',
            'passed': status in ('passed', 'finished'),
            'staff': _position_staff(event) if staff_view else None,
            'volunteer': {
                'location': location, 'dates': event_date_range(event.first_day, event.last_day),
                'status': status, 'pill': event_status_pill(event), 'open': has_open_shift(event.shifts.all()),
            } if not staff_view else None,
        })
    return {'staffView': staff_view, 'hidePassed': context['hide_passed'], 'rows': rows}
