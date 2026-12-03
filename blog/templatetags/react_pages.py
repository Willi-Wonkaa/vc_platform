"""Explicit presentation payloads for incremental React migration.

No ORM, new endpoints or permission rules: the existing Django views select
the objects and provide the role flags. Never serialize a model or context wholesale.
"""
from urllib.parse import urlencode

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.middleware.csrf import get_token
from django.template.defaultfilters import truncatewords
from django.templatetags.static import static
from django.urls import reverse
from django.utils.encoding import force_str

from blog.services.formatting import fmt_date, fmt_num, fmt_time
from blog.templatetags.custom_tags import versioned_static
from blog.templatetags import (
    react_applications, react_directory, react_event_day, react_hubs, react_navigation,
    react_positions, react_profile, react_volunteer,
)

register = template.Library()
BUNDLE = 'blog/react/pages.js'


@register.simple_tag
def react_bundle_url():
    """Unbuilt checkouts retain Django rendering, including manifest storage."""
    if settings.DEBUG and not finders.find(BUNDLE):
        return ''
    try:
        return versioned_static(BUNDLE)
    except ValueError:
        # WhiteNoise manifest may predate the optional React build.
        return ''


def _text(value):
    return str(value) if value is not None else ''


def _location(location):
    return _text(location.name) if location else ''


def _public_events(context):
    return {
        'landing': bool(context.get('landing')),
        'botUrl': context.get('bot_url') or '',
        'loginUrl': reverse('login'),
        'registerUrl': reverse('register'),
        'events': [
            {
                'title': _text(event.title),
                'url': reverse('public_event_detail', args=[event.public_token]),
                'firstDay': fmt_date(event.first_day) if event.first_day else '',
                'lastDay': fmt_date(event.last_day) if event.last_day else '',
                'location': _location(event.location),
                'description': _text(truncatewords(event.description, 40)) if event.description else '',
            }
            for event in context.get('events', ())
        ],
    }


def _public_event(context):
    event = context['event']
    status = event.compute_status()
    apply_url = context['apply_next']
    authenticated = context['request'].user.is_authenticated
    return {
        'event': {
            'title': _text(event.title),
            'description': _text(event.description),
            'status': status,
            'statusLabel': dict(event.STATUS_CHOICES).get(status, status),
            'location': _location(event.location),
            'mapUrl': _text(event.location.map_link) if event.location else '',
        },
        'shifts': [
            {
                'id': shift.pk,
                'day': fmt_date(shift.day),
                'start': fmt_time(shift.start_time),
                'end': fmt_time(shift.end_time),
                'location': _location(shift.location),
            }
            for shift in context.get('shifts', ())
        ],
        'apply': {
            'url': apply_url if authenticated else reverse('login') + '?' + urlencode({'next': apply_url}),
            'modalTitle': f'Подать заявку: {event.title}' if authenticated else '',
        },
    }


def _dashboard(context):
    request = context['request']
    user = request.user
    manager = bool(context.get('is_manager'))
    appearance = context.get('active_appearance')
    minecraft = getattr(appearance, 'key', None) == 'minecraft'
    if isinstance(appearance, dict):
        minecraft = appearance.get('key') == 'minecraft'
    scene = 'blog/appearances/minecraft/scene/'
    stats = [
        {'value': fmt_num(user.total_hours), 'label': 'Часов всего', 'icon': static(scene + 'badge-heart.png') if minecraft else ''},
        {'value': fmt_num(user.season_hours), 'label': 'Часов за сезон', 'icon': static(scene + 'badge-calendar.png') if minecraft else ''},
        {'value': _text(user.total_event_count), 'label': 'Мероприятий всего', 'icon': static(scene + 'badge-handshake.png') if minecraft else ''},
    ]
    actions = [
        {'url': reverse('event_list'), 'label': 'Мероприятия'},
        {'url': reverse('application_create'), 'label': 'Подать заявку', 'modalTitle': 'Подать заявку на мероприятие'},
    ]
    incidents = []
    if manager:
        stats.extend([
            {'value': _text(context.get('new_applications_count')), 'label': 'Новых заявок'},
            {'value': _text(context.get('open_events_count')), 'label': 'Открытых наборов'},
        ])
        actions.extend([
            {'url': reverse('event_create'), 'label': 'Новое мероприятие', 'modalTitle': 'Новое мероприятие'},
            {'url': reverse('import_preview'), 'label': 'Импорт Excel'},
            {'url': reverse('pending_applications'), 'label': 'Необработанные заявки'},
            {'url': reverse('report_period'), 'label': 'Отчёт за период'},
        ])
        for item in context.get('incidents', ()):
            if item.kind == 'pgas_verification':
                continue
            tone, label = {
                'tg_collision': ('danger', 'Коллизия Telegram'),
                'event_ongoing': ('warning', 'Мероприятие идёт'),
            }.get(item.kind, ('neutral', item.get_kind_display()))
            incidents.append({
                'id': item.pk, 'tone': tone, 'label': label, 'text': _text(item.text),
                'userUrl': reverse('profile_detail', args=[item.related_user_id]) if item.related_user_id else '',
                'eventUrl': reverse('event_detail', args=[item.related_event_id]) if item.related_event_id else '',
                'resolveUrl': reverse('incident_resolve', args=[item.pk]),
            })
    welcome = None
    if minecraft:
        light = context.get('minecraft_hero_light_asset')
        dark = context.get('minecraft_hero_dark_asset')
        welcome = {'light': static(light) if light else '', 'dark': static(dark) if dark else ''}
    return {
        'name': _text(user.full_name), 'role': _text(context.get('role_label')),
        'manager': manager, 'stats': stats, 'actions': actions, 'incidents': incidents,
        'welcome': welcome, 'csrfToken': get_token(request) if manager else '',
    }


def _event_list(context):
    """Existing service aggregates only; never compute counts in the browser."""
    rows = []
    for group in context.get('event_groups', ()):
        tone, label = {
            'logged': ('success', 'Проставлено'),
            'pending': ('warning', 'Не проставлено'),
        }.get(group.dobro_status, ('neutral', 'Не требуется'))
        rows.append({
            'id': group.pk,
            'href': reverse('event_group_detail', args=[group.pk]),
            'title': _text(group.title),
            'managers': _text(group.managers_label),
            'searchText': f'{group.title} {group.managers_label}',
            'recruit': {
                'approved': group.approved, 'needed': group.needed,
                'percent': group.recruit_percent, 'displayPercent': fmt_num(group.recruit_percent),
            },
            'applications': {
                'approved': group.applications_processed, 'needed': group.applications_total,
                'percent': group.applications_percent, 'displayPercent': fmt_num(group.applications_percent),
            },
            'dobro': {'status': group.dobro_status, 'tone': tone, 'label': label},
        })
    return {'rows': rows, 'createUrl': reverse('event_group_create') if context.get('is_manager') else ''}


def _personal_qr(context):
    # The protected image endpoint keeps the permanent QR token out of JSON.
    return {'imageUrl': reverse('personal_qr_png')}


def _form_field(bound):
    """Pass only Django-rendered, escaped widget markup; never serialize a password value."""
    # PasswordInput normally suppresses bound values. Enforce it explicitly so
    # a future widget setting cannot expose credentials in the React payload.
    widget = bound.field.widget
    if getattr(widget, 'input_type', None) == 'password' and getattr(widget, 'render_value', False):
        raise ValueError('Password widgets must not render submitted values')
    return {
        'name': bound.name,
        'id': bound.id_for_label,
        'label': _text(bound.label),
        'required': bound.field.required,
        'widgetHtml': str(bound.as_widget()),
        'errors': [_text(error) for error in bound.errors],
    }


def _auth_form(context):
    return {
        'csrfToken': get_token(context['request']),
        'next': _text(context.get('next')),
        'fields': [_form_field(field) for field in context['form'] if field.name != 'pd_consent'],
        'errors': [_text(error) for error in context['form'].non_field_errors()],
    }


def _login(context):
    payload = _auth_form(context)
    target = payload['next']
    payload.update({
        'registerUrl': reverse('register') + ('?' + urlencode({'next': target}) if target else ''),
        'botUrl': _text(context.get('volunteer_bot_url')),
    })
    return payload


def _register(context):
    payload = _auth_form(context)
    consent = context['form']['pd_consent']
    payload.update({
        'loginUrl': reverse('login'),
        'policyUrl': _text(context.get('pd_policy_url')),
        'consent': bool(consent.value()),
        'consentErrors': [_text(error) for error in consent.errors],
    })
    return payload


def _users(context):
    from blog.services.react_user_table import table_payload
    return {
        **table_payload(context),
        'url': reverse('user_list'),
        'owner': str(context['request'].user.pk),
        'bird': static('blog/appearances/minecraft/scene/table-bird.png')
        if getattr(context.get('active_appearance'), 'key', None) == 'minecraft' else '',
    }


def _standalone_fields(form) -> dict:
    fields, hidden = [], []
    errors = [force_str(error) for error in form.non_field_errors()]
    for bound in form:
        field = _form_field(bound)
        if bound.is_hidden:
            hidden.append({'name': field['name'], 'widgetHtml': field['widgetHtml']})
            errors.extend(f'({bound.name}) {error}' for error in field['errors'])
            continue
        field.update({
            'help': _text(bound.help_text), 'helpId': f'{bound.auto_id}_helptext' if bound.auto_id else '',
            'fieldset': bool(bound.use_fieldset), 'cssClass': bound.css_classes(),
        })
        fields.append(field)
    return {'fields': fields, 'hidden': hidden, 'errors': errors}


def _standalone_form(context) -> dict:
    """Стандартная Django-форма в полном экране, с прежней AJAX-модалкой."""
    return {
        **_standalone_fields(context['form']),
        'title': _text(context.get('title')) or _text(context.get('form_title')),
        'maxWidth': context.get('form_width'), 'csrfToken': get_token(context['request']),
        'enctype': context.get('form_enctype') or 'application/x-www-form-urlencoded',
        'button': _text(context.get('submit_label')) or 'Сохранить',
    }


def _excel_import(context) -> dict:
    """Загрузка файла на прежний маршрут, включая привязку к позиции."""
    position = context.get('fixed_event')
    return {
        **_standalone_fields(context['form']),
        'csrfToken': get_token(context['request']), 'enctype': 'multipart/form-data',
        'fixedEvent': {'id': position.pk, 'title': position.title} if position else None,
        'action': reverse('import_preview') + (f'?event={position.pk}' if position else ''),
    }


_BUILDERS = {
    'public-events': _public_events,
    'public-event': _public_event,
    'dashboard': _dashboard,
    'navigation': react_navigation.navigation,
    'login': _login,
    'register': _register,
    'complete-profile': _auth_form,
    'account-link': react_profile.account_link,
    'own-profile': react_volunteer.own_profile,
    'public-experience': react_volunteer.public_experience,
    'profile-stats': react_profile.profile_stats,
    'achievements': react_profile.achievements,
    'event-list': _event_list,
    'event-archive': react_directory.event_archive,
    'group-positions': react_positions.group_positions,
    'position-header': react_positions.position_header,
    'position-shifts': react_positions.position_shifts,
    'pending-applications': react_applications.pending,
    'pool-table': react_applications.pool_table,
    'excel-import': _excel_import,
    'standalone-form': _standalone_form,
    'event-roster': react_event_day.roster,
    'event-day': react_event_day.dashboard,
    'personal-qr': _personal_qr,
    'report-views': react_hubs.report_views,
    'personal-settings': react_hubs.personal_settings,
    'management-settings': react_hubs.management_settings,
    'organization-detail': react_directory.organization,
    'organizer-detail': react_directory.organizer,
    'role-invitations': react_directory.invitations,
    'tech-tools': react_hubs.tech_tools,
    'users': _users,
}


@register.simple_tag(takes_context=True)
def react_page_data(context, page):
    """Готовит разрешённые поля конкретного React-корня для json_script."""
    return {'schema': 1, **_BUILDERS[page](context)}
