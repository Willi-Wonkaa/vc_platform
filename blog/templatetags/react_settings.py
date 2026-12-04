"""Поля менеджерских справочников и сезонной панели, уже выбранные вьюхами."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import truncatechars
from django.urls import reverse
from django.utils.formats import localize
from django.utils.timezone import template_localtime

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_num, tg_username


def _reference(kind: str, create_route: str, rows: list[dict]) -> dict:
    return {'kind': kind, 'createUrl': reverse(create_route), 'rows': rows}


def locations(context) -> dict:
    """Строки локаций и ссылка редактирования внутри менеджерской панели."""
    return _reference('locations', 'location_create', [{
        'id': item.pk, 'name': item.name, 'description': truncatechars(item.description or '—', 120),
        'sortDescription': item.description or '', 'mapUrl': item.map_link,
        'searchText': f'{item.name} {item.description or ""}', 'editUrl': reverse('location_edit', args=[item.pk]),
    } for item in context['locations']])


def organizations(context) -> dict:
    """Название организации и готовые агрегаты, которые выводит таблица."""
    return _reference('organizations', 'organization_create', [{
        'id': item.pk, 'name': item.name, 'searchText': item.name, 'href': reverse('organization_detail', args=[item.pk]),
        'events': item.events_count, 'volunteers': item.volunteers_count,
        'rating': fmt_num(item.internal_rating) or '—', 'sortRating': float(item.internal_rating or 0),
    } for item in context['organizations']])


def organizers(context) -> dict:
    """Контакты организаторов, доступные только в менеджерской панели."""
    rows = []
    for item in context['organizers']:
        name = ' '.join(filter(None, (item.first_name, item.last_name)))
        rows.append({
            'id': item.pk, 'name': name, 'href': reverse('organizer_detail', args=[item.pk]),
            'searchText': ' '.join(filter(None, (name, item.phone, item.telegram_username, item.email))),
            'phone': item.phone or '', 'telegram': tg_username(item.telegram_username),
            'sortTelegram': item.telegram_username or '', 'email': item.email or '',
        })
    return _reference('organizers', 'organizer_create', rows)


def perks(context) -> dict:
    """Строки справочника плюшек с прежними операциями редактирования и удаления."""
    return {
        **_reference('perks', 'perk_create', [{
            'id': item.pk, 'name': item.name, 'searchText': item.name,
            'editUrl': reverse('perk_edit', args=[item.pk]), 'deleteUrl': reverse('perk_delete', args=[item.pk]),
        } for item in context['perks']]),
        'csrfToken': get_token(context['request']),
    }


def letters(context) -> dict:
    """Ссылки на редактор, удаление и признак наличия PDF-фона."""
    return {
        **_reference('letters', 'letter_template_create', [{
            'id': item.pk, 'name': item.title, 'background': item.has_background,
            'editUrl': reverse('letter_template_editor', args=[item.pk]),
            'deleteUrl': reverse('letter_template_delete', args=[item.pk]),
        } for item in context['templates']]),
        'csrfToken': get_token(context['request']),
    }


def constants(context) -> dict:
    """Вывод значений и ссылки на действующий редактор с капчей."""
    return {'kind': 'constants', 'rows': [{
        'id': item.pk, 'name': item.name, 'value': str(item.value), 'description': item.description or '—',
        'editUrl': reverse('const_edit', args=[item.pk]),
    } for item in context['consts']]}


def seasons(context) -> dict:
    """Строки сезонов и POST по существующему маршруту настроек."""
    return {
        'action': reverse('settings') + '?tab=seasons', 'csrfToken': get_token(context['request']),
        'rows': [{
            'id': item.pk, 'start': date(item.start_season), 'end': date(item.end_season),
            'created': localize(template_localtime(item.created_at)),
        } for item in context['seasons']],
    }


def _edit_actions(item, name, route):
    return {
        'id': item.pk, 'name': name, 'searchText': name,
        'editUrl': reverse(route + '_edit', args=[item.pk]), 'deleteUrl': reverse(route + '_delete', args=[item.pk]),
    }


def categories(context) -> dict:
    return {
        'csrfToken': get_token(context['request']), 'createTheme': reverse('category_create') + '?kind=category',
        'createFunction': reverse('category_create'), 'createPosition': reverse('position_template_create'),
        'themes': [{**_edit_actions(item, item.name, 'category'), 'count': item.functions_count}
                   for item in context['themes']],
        'functions': [{
            **_edit_actions(item, item.name, 'category'), 'count': item.pool_count,
            'categories': ', '.join(category.name for category in item.default_categories.all()),
            'positionUrl': reverse('position_template_create') + f'?category={item.pk}',
        } for item in context['categories']],
        'positions': [{
            **_edit_actions(item, item.name, 'position_template'), 'category': item.category.name,
            'searchText': f'{item.name} {item.category.name}',
        } for item in context['templates']],
    }


def hard_bans(context) -> dict:
    return {
        'csrfToken': get_token(context['request']), 'addUrl': reverse('hard_ban_add'),
        'rows': [{
            'id': ban.pk, 'nick': ban.telegram_username, 'telegramId': ban.telegram_id,
            'name': ban.user.full_name if ban.user else '',
            'profile': reverse('profile_detail', args=[ban.user.pk]) if ban.user else '',
            'note': ban.note or '', 'by': ban.added_by.full_name if ban.added_by else '—',
            'when': date(ban.created_at, 'd.m.Y H:i'), 'sortWhen': date(ban.created_at, 'c'),
            'deleteUrl': reverse('hard_ban_delete', args=[ban.pk]),
            'searchText': f'{ban.telegram_username} {ban.user.full_name if ban.user else ""} {ban.note or ""}',
        } for ban in context['bans']],
    }


def requirements(context) -> dict:
    rows = []
    for section in context['sections']:
        item = section['requirement']
        automatic = item.check_type == 'age'
        rows.append({
            **_edit_actions(item, item.title, 'requirement'), 'description': item.description, 'automatic': automatic,
            'addUrl': reverse('requirement_exception_add', args=[item.pk]) if not automatic else '',
            'reasonWidget': str(section['exception_form']['reason'].as_widget()) if not automatic else '',
            'exceptions': [{
                'id': exc.pk, 'name': exc.user.full_name, 'reason': exc.reason or '—',
                'profile': reverse('profile_detail', args=[exc.user_id]),
                'removeUrl': reverse('requirement_exception_remove', args=[exc.pk]),
            } for exc in section['exceptions']] if not automatic else [],
        })
    return {'csrfToken': get_token(context['request']), 'createUrl': reverse('requirement_create'), 'rows': rows}


def _role_panel(context, actions) -> dict:
    sections = context['role_sections']
    return {
        'csrfToken': get_token(context['request']),
        'sections': [{
            'action': action, 'count': sections[action]['users_count'],
            'question': sections[action]['captcha_question'], 'preselect': sections[action].get('preselect_json') or '',
        } for action in actions],
    }


def managers(context) -> dict:
    return _role_panel(context, ('assign_manager', 'revoke_manager'))


def team_leaders(context) -> dict:
    return {
        **_role_panel(context, ('assign_team_lead', 'revoke_team_lead')),
        'temporaryUrl': reverse('settings_temp_team_lead'), 'positions': list(context['temp_tl_positions']),
    }
