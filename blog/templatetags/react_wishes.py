"""Вывод таблички желающих с серверными действиями, доступными на конкретной странице."""

from urllib.parse import urlencode

from django.middleware.csrf import get_token
from django.urls import reverse

from blog.templatetags.react_formatting import date


def _taken(wish, group_id) -> dict:
    shift = wish.taken_shift if wish.taken_shift_id else None
    group = wish.taken_event_group if wish.taken_event_group_id and wish.taken_event_group_id != group_id else None
    return {
        'dateTime': date(wish.taken_at, 'd.m.Y H:i'), 'day': date(wish.taken_at, 'd.m'),
        'name': wish.taken_by.full_name if wish.taken_by else '', 'archived': wish.archived,
        'hideOn': date(wish.hide_on, 'd.m'),
        'shift': {'label': f'{shift.event.title} · {date(shift.day, "d.m")}', 'url': reverse('event_detail', args=[shift.event_id])}
        if shift else None,
        'group': {'title': group.title, 'url': reverse('event_group_detail', args=[group.pk])} if group else None,
        'returnUrl': reverse('volunteer_wish_untake', args=[wish.pk]) if wish.can_untake else '',
    }


def _row(wish, group_id, next_url) -> dict:
    group = wish.event_group
    name = wish.display_name
    author = wish.added_by.full_name if wish.added_by else ''
    event = group.title if group else wish.event_hint or ''
    telegram = wish.telegram_username or ''
    phone = wish.phone or ''
    next_query = urlencode({'next': next_url})
    take_query = urlencode({'group': group_id, 'next': next_url}) if group_id else next_query
    return {
        'id': wish.pk, 'name': name, 'fullName': wish.full_name if wish.user_id and wish.full_name != name else '',
        'profileUrl': reverse('profile_detail', args=[wish.user_id]) if wish.user_id else '',
        'telegram': telegram, 'phone': phone, 'event': event,
        'eventUrl': reverse('event_group_detail', args=[group.pk]) if group else '', 'match': getattr(wish, 'match', ''),
        'day': date(wish.wish_date, 'd.m'), 'sortDay': date(wish.wish_date, 'Y-m-d'), 'position': wish.position_hint or '',
        'author': author, 'created': date(wish.created_at, 'd.m.Y'), 'sortCreated': date(wish.created_at, 'Y-m-d H:i'),
        'source': 'бот' if wish.source == 'bot' else 'сайт', 'message': wish.raw_text,
        'taken': _taken(wish, group_id) if wish.is_taken else None,
        'takeUrl': reverse('volunteer_wish_take', args=[wish.pk]) if not wish.is_taken else '',
        'takeShiftUrl': reverse('volunteer_wish_take_shift', args=[wish.pk]) + '?' + take_query if not wish.is_taken else '',
        'editUrl': reverse('volunteer_wish_edit', args=[wish.pk]) + '?' + next_query if wish.can_edit else '',
        'deleteUrl': reverse('volunteer_wish_delete', args=[wish.pk]) if wish.can_edit else '',
        'searchText': ' '.join(filter(None, (name, telegram, phone, wish.event_hint, event, wish.position_hint, author))),
    }


def _page_data(request) -> dict:
    return {'csrfToken': get_token(request), 'next': request.get_full_path(), 'addUrl': reverse('volunteer_wish_add')}


def wishes(context) -> dict:
    """Основная таблица и серверные ссылки переключателей статуса."""
    request = context['request']
    data = _page_data(request)
    status = context['status']
    hidden = context['hide_taken']
    return {
        **data, 'profileUrl': reverse('profile_detail', args=[request.user.pk]), 'hideDays': context['hide_days'],
        'filters': [{
            'label': label, 'url': '?' + urlencode({'status': key, **({'hide_taken': 1} if hidden and key != 'archive' else {})}),
            'active': key == status,
        } for key, label in context['filters'].items()],
        'toggle': {'label': 'Показать забранных' if hidden else 'Скрыть забранных',
                   'url': '?' + urlencode({'status': status, **({} if hidden else {'hide_taken': 1})})}
        if status != 'archive' else None,
        'rows': [_row(wish, None, data['next']) for wish in context['wishes']],
    }


def group_wishes(context) -> dict:
    """Подборка для мероприятия с сохранением раздельных совпадений и остальных желающих."""
    data = _page_data(context['request'])
    group_id = context['event_group'].pk
    table = context['wish_table']
    hidden = context['wishes_hide_taken']
    return {
        **data, 'groupId': group_id, 'listUrl': reverse('volunteer_wishes'), 'openCount': table['open_count'],
        'toggle': {'label': 'Показать забранных' if hidden else 'Скрыть забранных',
                   'url': '?#wishes' if hidden else '?wishes_hide_taken=1#wishes'},
        'matched': [_row(wish, group_id, data['next']) for wish in table['matched']],
        'others': [_row(wish, group_id, data['next']) for wish in table['others']],
    }
