"""Отображение мероприятий и пула из выбранных Django полей."""

from django.middleware.csrf import get_token
from django.urls import reverse

from blog.templatetags.react_formatting import date


def pool_filters(context) -> dict:
    """GET-фильтры сохраняют имена полей и набор дат с сервера."""
    group = context['event_group']
    return {
        'title': group.title, 'groupUrl': reverse('event_group_detail', args=[group.pk]),
        'days': [{'value': value, 'label': label} for value, label in context['day_choices']],
        'selected': list(context['selected_days']), 'query': context['query'], 'hideTaken': context['hide_taken'],
    }


def hq(context) -> dict:
    """Дни и назначения из менеджерского блока, который открывает вьюха."""
    args = [context['event_group'].pk]
    return {
        'csrfToken': get_token(context['request']), 'addUrl': reverse('event_group_hq_add', args=args),
        'removeUrl': reverse('event_group_hq_remove', args=args),
        'rows': [{
            'id': date(row['day'], 'Y-m-d'), 'label': date(row['day'], 'd.m.Y'), 'shortDay': date(row['day'], 'd.m'),
            'people': [{'id': user.pk, 'label': user.full_name} for user in row['users']],
            'automatic': [{'id': user.pk, 'label': user.full_name} for user in row['auto_users']],
        } for row in context['hq_days']],
    }


def group_toolbar(context) -> dict:
    """Действия и ссылки карточки мероприятия по подготовленным вьюхой признакам."""
    group = context['event_group']
    args = [group.pk]
    sheet = getattr(group, 'sheet_link', None)
    manager = context.get('is_manager')
    recruit_open = context['group_recruitment_open']
    show_day = context['day_dashboard_can_view']
    my_request = context.get('pool_my_request')
    return {
        'title': group.title, 'eventsUrl': reverse('event_list'), 'sheetUrl': sheet.google_url if sheet else '',
        'dashboardUrl': reverse('event_group_dashboard', args=args) if show_day else '',
        'rosterUrl': reverse('event_group_roster', args=args) if show_day else '',
        'poolUrl': reverse('event_group_pool', args=args) if context['pool_can_view'] else '',
        'requestUrl': reverse('pool_request_create', args=args) if context['pool_has_open_days'] or my_request else '',
        'requestLabel': 'Моя заявка на мероприятие' if my_request else 'Подать заявку на мероприятие',
        'applyUrl': reverse('application_create'), 'csrfToken': get_token(context['request']) if manager else '',
        'manager': {
            'exportUrl': reverse('event_group_roster_export', args=args), 'sheetEditUrl': reverse('event_sheet_link', args=args),
            'planUrl': reverse('event_sheet', args=args), 'editUrl': reverse('event_group_edit', args=args),
            'deleteUrl': reverse('event_group_delete', args=args), 'addUrl': reverse('event_create') + f'?group={group.pk}',
            'recruitUrl': reverse('event_group_close_recruitment' if recruit_open else 'event_group_open_recruitment', args=args),
            'recruitOpen': recruit_open, 'closeUrl': reverse('event_group_close', args=args) if context['has_unfinished_positions'] else '',
        } if manager else None,
    }
