"""Шапка позиции и смены из существующего контекста страницы мероприятия."""

from django.middleware.csrf import get_token
from django.urls import reverse
from django.utils.formats import localize
from django.utils.timezone import template_localtime

from blog.templatetags.react_formatting import date, time
from blog.services.formatting import fmt_num
from blog.templatetags.custom_tags import chip_color, event_date_range, event_status_pill, has_open_shift, star_rating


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


def _contact(user) -> dict:
    return {'name': user.full_name, 'url': reverse('profile_detail', args=[user.pk])}


def _dashboard(context) -> dict | None:
    if not context['can_view_applications']:
        return None
    manager = context.get('event_manager')
    return {
        'id': context['event'].pk, 'leaders': [_contact(staff.user) for staff in context['team_leads']],
        'manager': _contact(manager) if manager else None, 'needed': context['needed'],
        'approved': context['approved_count'], 'percent': context['recruit_percent'], 'overflow': context['recruit_overflow'],
        'days': [{
            'id': entry['shift'].pk, 'day': date(entry['shift'].day, 'd.m.y'), 'shortDay': date(entry['shift'].day, 'd.m'),
            'approved': entry['approved_count'], 'needed': entry['needed'], 'percent': entry['percent'],
            'overflow': entry['recruit_overflow'],
        } for entry in context['shifts_with_recruitment']] if context['needed'] else [],
    }


def _meal_counts(meals) -> list[dict]:
    return [{'title': meal['title'], 'issued': meal['issued']} for meal in meals]


def _situation(context) -> dict | None:
    stats = context.get('position_stats')
    if not stats:
        return None
    total = stats['total']
    return {
        'total': {key: total[key] for key in ('approved', 'needed', 'new', 'arrived', 'people', 'on_shift', 'badges')},
        'meals': _meal_counts(total['meals']),
        'shifts': [{
            **{key: row[key] for key in ('approved', 'needed', 'arrived', 'on_shift', 'badges', 'new', 'arrived_pct')},
            'id': row['shift'].pk, 'day': date(row['shift'].day, 'd.m.y'),
            'label': date(row['shift'].day, 'd.m') + ' ' + time(row['shift'].start_time, 'H:i'),
            'meals': _meal_counts(row['meals']),
        } for row in stats['shifts']],
    }


def position_overview(context) -> dict:
    """Общие данные, а также разрешённые служебные сводки позиции."""
    event = context['event']
    is_manager = context.get('is_manager')
    logs = context.get('application_change_logs')
    dobro = None
    if is_manager and context['is_finished'] and event.dobro_ru_link_kind != 'none':
        dobro = {'url': event.dobro_ru_link, 'logged': event.dobro_ru_hours_logged,
                 'toggleUrl': reverse('event_dobro_toggle', args=[event.pk])}
    return {
        'status': event_status_pill(event), 'description': event.description or 'Без описания',
        'location': event.location.name if event.location else '—',
        'organization': event.organization.name if event.organization else '—',
        'scale': event.get_scale_display() if event.scale else '', 'peopleHelped': event.people_helped,
        'categories': [{'id': item.id, 'title': item.name, 'tone': chip_color(item.id)} for item in context['categories']],
        'perks': [{'id': item.id, 'title': item.name, 'tone': chip_color(item.id)} for item in context['perks']],
        'requirements': [{'id': item.id, 'title': item.title, 'tone': chip_color(item.id), 'description': item.description}
                         for item in context['requirements']],
        'published': (localize(template_localtime(event.published_at)) or '') if is_manager else None,
        'announcementUrl': event.post_in_chanel_link, 'dashboard': _dashboard(context), 'situation': _situation(context),
        'dobro': dobro, 'markReadUrl': reverse('event_change_log_mark_read', args=[event.pk]) if logs else '',
        'logs': [{'id': log.pk, 'kind': log.kind, 'text': log.text, 'created': date(log.created_at, 'd.m.Y H:i')}
                 for log in logs] if logs else [],
        'csrfToken': get_token(context['request']) if dobro or logs else '',
    }


def participant_feedback(context) -> dict:
    """Отзывы и ссылки в части страницы, которую вьюха разрешила участнику."""
    event = context['event']
    return {
        'count': context['volunteers_count'], 'chat': event.chat_link, 'dobro': event.dobro_ru_link,
        'submitted': bool(context.get('my_feedback')), 'reviewCount': context['feedback_count'],
        'average': fmt_num(context['avg_rating']) if context['avg_rating'] else '',
        'reviewUrl': reverse('event_feedback_add', args=[event.pk]) if context.get('feedback_form') else '',
        'reviews': [{
            'id': review.pk, 'rating': fmt_num(review.rating), 'stars': star_rating(review.rating),
            'date': date(review.created_at, 'd.m.Y H:i'), 'comment': review.comment,
        } for review in context['feedbacks']],
        'csrfToken': get_token(context['request']) if context.get('feedback_form') else '',
    }


def position_comments(context) -> dict:
    """Внутренние комментарии без автора и доступная форма добавления."""
    form = context.get('comment_form')
    return {
        'comments': [{'id': item.pk, 'text': item.text, 'date': date(item.created_at, 'd.m.Y H:i')}
                     for item in context['comments']] if context['can_manage_applications'] else [],
        'form': {'widgetHtml': str(form['text'].as_widget())} if form else None,
        'url': reverse('event_comment_add', args=[context['event'].pk]) if form else '',
        'csrfToken': get_token(context['request']) if form else '',
    }
