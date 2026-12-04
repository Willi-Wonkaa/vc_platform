"""Данные таблиц заявок и пула из уже проверенного серверного контекста."""

from urllib.parse import urlencode

from django.middleware.csrf import get_token
from django.template.defaultfilters import truncatechars
from django.templatetags.static import static
from django.urls import reverse
from django.utils.formats import localize
from django.utils.timezone import template_localtime

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_num, tg_username
from blog.services.position_pool import position_full_title


def pending(context) -> dict:
    """Показывает только заявки и действия из менеджерской страницы."""
    rows = []
    for application in context['applications']:
        submitted = application.submitted_at or application.created_at
        name = f'{application.first_name} {application.last_name or ""}'.strip()
        telegram = application.telegram_username or ''
        phone = application.phone or ''
        rows.append({
            'id': application.pk, 'href': reverse('event_detail', args=[application.event_id]) + '#applications',
            'title': position_full_title(application.event), 'sortTitle': application.event.title,
            'name': name, 'telegram': tg_username(telegram), 'sortTelegram': telegram,
            'phone': phone or (application.user.email if application.user else None) or '—', 'sortPhone': phone,
            'submitted': localize(template_localtime(submitted)), 'sortSubmitted': date(submitted, 'U'),
            'searchText': f'{application.event.title} {name} {telegram} {phone}',
            'processUrl': reverse('application_process', args=[application.pk]),
        })
    request = context['request']
    minecraft = getattr(context.get('active_appearance'), 'key', '') == 'minecraft'
    return {
        'rows': rows, 'pendingCount': context['pending_count'], 'next': request.get_full_path(),
        'csrfToken': get_token(request), 'processAllUrl': reverse('application_process_all'),
        'addUrl': reverse('application_manual_create'), 'importUrl': reverse('import_preview'),
        'minecraft': minecraft,
        'ornaments': {
            'light': static('blog/appearances/minecraft/scene/table-vines-day.png'),
            'dark': static('blog/appearances/minecraft/scene/table-vines-night.png'),
        } if minecraft else None,
    }


def import_preview(context) -> dict:
    """Строки предпросмотра, которые выводит менеджерский шаблон импорта."""
    position = context.get('fixed_event')
    return {
        'fixedTitle': position.title if position else '',
        'backUrl': reverse('event_detail', args=[position.pk]) if position else reverse('pending_applications'),
        'errors': [str(error) for error in context['errors']],
        'blocked': bool(context['has_missing_events']),
        'commitUrl': reverse('import_commit'), 'csrfToken': get_token(context['request']),
        'missingEvents': [
            {'title': title, 'url': reverse('event_create') + '?' + urlencode({'title': title, 'from_import': 1})}
            for title in context['missing_event_titles']
        ],
        'rows': [{
            'id': index, 'title': row['event_title'], 'missing': row['event_missing'],
            'name': ' '.join(row[key] for key in ('first_name', 'last_name', 'middle_name') if row.get(key)),
            'telegram': tg_username(row.get('telegram_username')), 'phone': row.get('phone') or '—',
            'profile': row['matched_user_label'],
        } for index, row in enumerate(context['rows'])],
    }


def import_mismatch(context) -> dict:
    """Подтверждение расхождения с сохранением серверной привязки к позиции."""
    position = context['fixed_event']
    return {
        'positionId': position.pk, 'title': position.title,
        'errors': [str(error) for error in context['errors']],
        'titles': list(context['mismatched_titles']), 'count': context['rows_count'],
        'backUrl': reverse('event_detail', args=[position.pk]),
        'action': reverse('import_preview') + '?' + urlencode({'event': position.pk}),
        'csrfToken': get_token(context['request']),
    }


def _pool_day(day: dict, *, group_id: int, manager: bool, viewer_id: int) -> dict:
    can_return = day['taken'] and (manager or getattr(day['taken_by'], 'pk', None) == viewer_id)
    return {
        'label': date(day['day'], 'd.m'), 'taken': day['taken'], 'takenLabel': day['taken_label'],
        'returnUrl': reverse('pool_return', args=[group_id, day['id']]) if can_return else '',
    }


def _pool_row(row: dict, *, by_day: bool, group_id: int, manager: bool, viewer_id: int) -> dict:
    user = row['user']
    selection = [row['day']] if by_day else row['days']
    day_rows = [_pool_day(day, group_id=group_id, manager=manager, viewer_id=viewer_id) for day in selection]
    entry_id = row['day']['id'] if by_day else row['request'].pk
    can_take = not row['day']['taken'] if by_day else bool(row['free_ids'])
    data = {
        'id': entry_id, 'profileUrl': reverse('profile_detail', args=[user.pk]),
        'first': user.first_name or '', 'last': user.last_name or '', 'age': row['age'],
        'telegram': tg_username(user.telegram_username), 'sortTelegram': user.telegram_username or '',
        'blacklisted': row['blacklisted'], 'days': day_rows, 'match': row['match'], 'canTake': can_take,
        'events': user.season_event_count, 'shifts': user.season_shift_count, 'stars': row['stars'],
        'hoursSeason': fmt_num(user.season_hours), 'hoursTotal': fmt_num(user.total_hours),
        'sortHoursSeason': float(user.season_hours), 'sortHoursTotal': float(user.total_hours),
        'comment': row['comment'] or '—',
    }
    if manager:
        data.update({'churn': fmt_num(row['churn']), 'sortChurn': float(row['churn'] or 0)})
    return data


def pool_table(context) -> dict:
    """Одна модель таблицы для пула, карточки мероприятия и страницы заявок."""
    group_id = context['event_group'].pk
    by_day = context.get('pool_view') == 'day'
    manager = bool(context.get('is_manager'))
    viewer_id = context['viewer'].pk
    positions = context.get('positions') or ()
    return {
        'byDay': by_day, 'showMatch': not by_day and bool(context.get('selected_days')),
        'showChurn': manager, 'tableId': context.get('table_id') or 'pool-table',
        'next': context.get('next_url') or '', 'takeUrl': reverse('pool_take', args=[group_id]),
        'csrfToken': get_token(context['request']), 'emptyText': context.get('empty_text') or 'В пуле пока никого.',
        'positions': [{
            'id': position.pk, 'title': position.title,
            'label': truncatechars(position.title, 22 if len(positions) == 1 else 28),
        } for position in positions],
        'rows': [_pool_row(row, by_day=by_day, group_id=group_id, manager=manager, viewer_id=viewer_id)
                 for row in context['rows']],
    }
