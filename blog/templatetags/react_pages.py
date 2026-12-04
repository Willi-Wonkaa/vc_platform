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

from blog.services.formatting import fmt_date, fmt_num, fmt_time, tg_username
from blog.templatetags.custom_tags import versioned_static
from blog.templatetags import (
    react_admin, react_applications, react_directory, react_event_day, react_flow_pages, react_groups, react_hubs,
    react_migration, react_navigation,
    react_positions, react_profile, react_qr, react_recruitment, react_reports, react_settings, react_volunteer, react_wishes,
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


def _position_feedback(context) -> dict:
    form = context.get('feedback_form')
    return {**react_positions.participant_feedback(context), 'fields': _standalone_fields(form) if form else None}


def _settings_seasons(context) -> dict:
    return {**react_settings.seasons(context), 'fields': _standalone_fields(context['season_form'])}


def _profile_edit_field(bound) -> dict:
    field = {**_form_field(bound), 'help': _text(bound.help_text)}
    if bound.name == 'preferred_contact_methods':
        field['options'] = [{'html': option.tag(), 'label': str(option.choice_label)} for option in bound]
        del field['widgetHtml']
    if bound.name == 'dobro_ru_id':
        field['absent'] = _form_field(bound.form['dobro_ru_absent'])
    return field


def _profile_editor(context) -> dict:
    """Редактирование текущего профиля либо анкеты, выбранной защищённой вьюхой."""
    request = context['request']
    user = context.get('target') or request.user
    own = user.pk == request.user.pk
    form = context['form']
    progress = form.completion
    return {
        'title': 'Редактирование профиля' if own else f'Редактирование профиля: {user.full_name}',
        'profileUrl': reverse('profile_detail', args=[user.pk]), 'next': _text(context.get('next')),
        'progress': {key: progress[key] for key in ('percent', 'filled', 'total')},
        'action': reverse('profile_edit') if own else reverse('profile_admin_edit', args=[user.pk]),
        'telegram': tg_username(user.telegram_username), 'verified': user.telegram_verified,
        'verifyUrl': reverse('verify_telegram_start') if own and not user.telegram_verified else '',
        'missing': list(context.get('missing_fields') or ()), 'csrfToken': get_token(request),
        'errors': [str(error) for error in form.non_field_errors()],
        'sections': [{'key': section['key'], 'title': section['title'],
                      'fields': [_profile_edit_field(field) for field in section['fields']]} for section in form.sections],
    }


def _profile_comment_form(context) -> dict:
    return {
        'title': context['title'], 'action': reverse('profile_comment_add', args=[context['target'].pk]),
        'fields': _standalone_fields(context['form']), 'csrfToken': get_token(context['request']),
        'submit': context.get('submit_label') or 'Добавить комментарий',
    }


def _external_experience_form(context) -> dict:
    return {'title': context['title'], 'fields': _standalone_fields(context['form']),
            'csrfToken': get_token(context['request']), 'submit': context.get('submit_label') or 'Сохранить'}


def _application_cancel(context) -> dict:
    form = context['form']
    shifts = form['shifts'] if 'shifts' in form.fields else None
    return {
        'title': context['title'], 'submit': context.get('submit_label') or 'Отменить заявку',
        'csrfToken': get_token(context['request']), 'reason': _form_field(form['reason']),
        'errors': [_text(error) for error in form.non_field_errors()],
        'shifts': {'id': shifts.id_for_label, 'label': shifts.label, 'options': [
            {'id': option.id_for_label, 'value': str(option.data['value']), 'label': option.choice_label,
             'selected': option.data['selected']} for option in shifts
        ]} if shifts else None,
    }


def _google_sheets_settings(context) -> dict:
    connection = context.get('google_connection')
    return {
        'backUrl': reverse('event_list'), 'email': connection.client_email if connection else '',
        'fields': _standalone_fields(context['form']), 'csrfToken': get_token(context['request']),
    }


def _named_form(context, names, submit='Сохранить') -> dict:
    form = context['form']
    return {
        'fields': {name: _form_field(form[name]) for name in names if name in form.fields},
        'errors': [_text(error) for error in form.non_field_errors()],
        'submit': context.get('submit_label') or submit,
        'csrfToken': get_token(context['request']),
    }


def _application_form(context) -> dict:
    application = context.get('application')
    return {
        **_named_form(context, ('event', 'selected_shifts', 'functions', 'role_in_event'), 'Отправить заявку'),
        'cancelUrl': reverse('application_cancel', args=[application.pk]) if application else '',
    }


def _manual_application(context) -> dict:
    fixed = context.get('fixed_event')
    return {
        'csrfToken': get_token(context['request']),
        'action': reverse('application_manual_create') + (f'?event={fixed.pk}' if fixed else ''),
        'fixed': {'id': fixed.pk, 'title': fixed.title} if fixed else None,
        'events': [{'id': event.pk, 'title': event.title} for event in context.get('events') or ()] if not fixed else [],
        'submit': context.get('submit_label') or 'Добавить',
    }


def _pool_request_form(context) -> dict:
    return {
        **_named_form(context, ('days', 'comment'), 'Сохранить' if context.get('pool_request') else 'Отправить заявку'),
        'group': context['group'].title,
    }


def _organization_form(context) -> dict:
    return _named_form(context, ('name', 'description', 'organizers', 'internal_rating', 'comment'))


def _organizer_form(context) -> dict:
    return _named_form(context, ('first_name', 'last_name', 'organizations', 'phone', 'email',
                                 'telegram_username', 'VK_username', 'whatsapp', 'comments'))


def _function_pool_form(context) -> dict:
    form = context['form']
    return {
        **_named_form(context, ('name', 'emoji', 'default_categories')),
        'emojiHelp': _text(form['emoji'].help_text) if 'emoji' in form.fields else '',
    }


def _constant_form(context) -> dict:
    return {
        **_named_form(context, ('value',)),
        'description': context['const'].description or '',
        'challenge': context['captcha_question'] if context.get('show_captcha') else '',
    }


def _event_group_editor(context) -> dict:
    form = context['form']
    return {
        **_named_form(context, ('title', 'dobro_ru_link', 'letter', 'managers', 'workbook', 'google_url')),
        'dobroHelp': _text(form['dobro_ru_link'].help_text),
        'letterHelp': _text(form['letter'].help_text),
    }


def _event_shift_editor(context) -> dict:
    return {
        **_named_form(context, ('day', 'start_time', 'end_time', 'location', 'volunteer_needed',
                                 'role_plan', 'recruit_status'), 'Добавить'),
        'rolePool': list(context['form'].role_pool),
        'staffing': list(context['volunteer_needed_options']),
    }


def _position_editor(context) -> dict:
    form = context['form']
    names = ('event_group', 'function_name', 'title', 'description', 'categories', 'requirements',
             'perks', 'team_leads', 'manager', 'location', 'chat_link')
    if form.show_closing_fields:
        names += ('people_helped', 'internal_comment', 'letter')
    payload = _named_form(context, names)
    if form.require_shift:
        payload['fields']['title']['widgetHtml'] = str(form['title'].as_hidden())
    function = form['function']
    return {
        **payload, 'function': {'id': function.id_for_label, 'name': function.html_name,
                                'label': function.label, 'value': _text(function.value()),
                                'errors': [_text(error) for error in function.errors]},
        'ownFunctions': list(form.function_own), 'otherFunctions': list(form.function_rest),
        'rolePool': list(form.default_role_pool),
        'positionPools': [{'id': key, 'names': list(items)} for key, items in form.function_pools.items()],
        'closing': form.show_closing_fields, 'needsShift': form.require_shift,
        'staffing': list(context.get('volunteer_needed_options') or ()),
        'shiftErrors': [
            {'number': number, 'text': shift.errors.as_text()}
            for number, shift in enumerate(getattr(form, 'shift_forms', ()), start=1) if shift.errors
        ],
    }


def _wish_form(context) -> dict:
    form = context['form']
    group = context.get('group')
    editing = bool(context.get('edit_mode'))
    taking = bool(context.get('take_mode'))
    names = ('telegram_username', 'phone', 'full_name', 'event_group', 'event_hint', 'wish_date', 'position_hint')
    if taking:
        names = ('shift', 'role')
    payload = _named_form(context, names, 'Забрать в смену' if taking else 'Сохранить')
    return {
        **payload, 'editing': editing, 'rawText': context.get('raw_text') or '', 'hasShifts': bool(context.get('has_shifts')),
        'group': {'id': group.pk, 'title': group.title} if group else None, 'next': context.get('next_url') or '',
        'missingAccount': taking and not context['wish'].user_id,
        'help': {name: _text(form[name].help_text) for name in names},
        'user': {'label': form['user'].label, 'errors': [_text(error) for error in form['user'].errors],
                 'preselect': context.get('user_preselect') or ''} if editing else None,
    }


def _event_sheet_import(context) -> dict:
    return {**_standalone_form(context), 'enctype': 'multipart/form-data', 'button': 'Связать таблицу'}


def _letter_editor(context) -> dict:
    template = context['template']
    payload = {
        'title': template.title, 'backUrl': reverse('settings') + '?tab=letters',
        'uploadUrl': reverse('letter_template_upload_bg', args=[template.pk]),
        'csrfToken': get_token(context['request']),
        'file': _form_field(context['upload_form']['background_pdf_file']), 'editor': None,
    }
    if template.has_background:
        keys = ('key', 'x', 'y', 'w', 'h', 'font_id', 'size', 'color', 'align', 'text')
        payload['editor'] = {
            'background': reverse('letter_template_background', args=[template.pk]),
            'save': reverse('letter_template_save_fields', args=[template.pk]),
            'preview': reverse('letter_template_preview', args=[template.pk]),
            'fontUpload': reverse('letter_font_upload'), 'fontFile': reverse('letter_font_file', args=[0]),
            'height': template.page_height_pt or 595, 'fieldKeys': dict(context['field_keys']),
            'fonts': [{'id': font.pk, 'name': font.name} for font in context['fonts']],
            'fields': [{key: field[key] for key in keys if key in field}
                       for field in template.fields_json or () if isinstance(field, dict)],
        }
    return payload


def _migration_upload(context, key, label) -> dict:
    return {
        **_standalone_fields(context[key]), 'enctype': 'multipart/form-data',
        'csrfToken': get_token(context['request']), 'button': label,
    }


def _migration_hub(context) -> dict:
    return {
        **react_migration.hub(context),
        'baseForm': _migration_upload(context, 'form', 'Загрузить базу'),
        'fapForm': _migration_upload(context, 'fap_form', 'Загрузить файлы ФиП'),
    }


def _migration_base(context) -> dict:
    return {
        **react_migration.base(context), 'csrfToken': get_token(context['request']),
        'fapForm': _migration_upload(context, 'fap_form', 'Загрузить файлы'),
    }


def _migration_group(context) -> dict:
    return {
        **react_migration.group(context), 'csrfToken': get_token(context['request']),
        'fapForm': _migration_upload(context, 'fap_form', 'Загрузить версию ФиП'),
    }


_BUILDERS = {
    'qr-result': react_qr.result,
    'captcha-modal': react_flow_pages.captcha,
    'invitation-created-modal': react_flow_pages.invitation_created,
    'migration-hub': _migration_hub,
    'migration-base': _migration_base,
    'migration-group': _migration_group,
    'migration-job': react_migration.job,
    'settings-categories': react_settings.categories,
    'settings-hard-ban': react_settings.hard_bans,
    'settings-requirements': react_settings.requirements,
    'settings-managers': react_settings.managers,
    'settings-team-leaders': react_settings.team_leaders,
    'public-events': _public_events,
    'public-event': _public_event,
    'dashboard': _dashboard,
    'navigation': react_navigation.navigation,
    'login': _login,
    'register': _register,
    'complete-profile': _auth_form,
    'account-link': react_profile.account_link,
    'own-profile': react_volunteer.own_profile,
    'staff-profile': react_volunteer.staff_profile,
    'profile-editor': _profile_editor,
    'profile-conflicts': react_volunteer.profile_conflicts,
    'public-experience': react_volunteer.public_experience,
    'profile-stats': react_profile.profile_stats,
    'achievements': react_profile.achievements,
    'event-list': _event_list,
    'event-archive': react_directory.event_archive,
    'group-positions': react_positions.group_positions,
    'group-toolbar': react_groups.group_toolbar,
    'group-hq': react_groups.hq,
    'group-wishes': react_wishes.group_wishes,
    'wishes': react_wishes.wishes,
    'captcha': react_flow_pages.captcha,
    'invitation-created': react_flow_pages.invitation_created,
    'invitation-detail': react_flow_pages.invitation_detail,
    'invitation-status': react_flow_pages.invitation_status,
    'hard-banned': react_flow_pages.hard_banned,
    'approve-all': react_flow_pages.approve_all,
    'appearance-settings': react_flow_pages.appearance,
    'close-position': react_flow_pages.close_position,
    'close-event-group': react_flow_pages.close_event_group,
    'application-cancel': _application_cancel,
    'application-form': _application_form,
    'manual-application': _manual_application,
    'pool-request-form': _pool_request_form,
    'organization-form': _organization_form,
    'organizer-form': _organizer_form,
    'function-pool-form': _function_pool_form,
    'constant-form': _constant_form,
    'event-group-editor': _event_group_editor,
    'event-shift-editor': _event_shift_editor,
    'position-editor': _position_editor,
    'account-archive': react_admin.account_archive,
    'account-merge': react_admin.account_merge,
    'port-health': react_admin.ports,
    'notification-queue': react_admin.notifications,
    'analytics-dashboard': react_admin.analytics,
    'analytics-journeys': react_admin.journeys,
    'event-sheet': react_flow_pages.event_sheet,
    'event-sheet-import': _event_sheet_import,
    'letter-editor': _letter_editor,
    'wish-form': _wish_form,
    'profile-comment-form': _profile_comment_form,
    'external-experience-form': _external_experience_form,
    'google-sheets-settings': _google_sheets_settings,
    'position-header': react_positions.position_header,
    'position-shifts': react_positions.position_shifts,
    'position-recruitment': react_recruitment.recruitment,
    'position-overview': react_positions.position_overview,
    'position-feedback': _position_feedback,
    'position-comments': react_positions.position_comments,
    'pending-applications': react_applications.pending,
    'pool-table': react_applications.pool_table,
    'pool-filters': react_groups.pool_filters,
    'excel-import': _excel_import,
    'import-preview': react_applications.import_preview,
    'import-mismatch': react_applications.import_mismatch,
    'standalone-form': _standalone_form,
    'modal-form': _standalone_form,
    'event-roster': react_event_day.roster,
    'event-day': react_event_day.dashboard,
    'personal-qr': _personal_qr,
    'qr-scanner': react_qr.scanner,
    'report-views': react_hubs.report_views,
    'report-scope': react_hubs.report_scope,
    'report-dashboard': react_reports.dashboard,
    'report-dobro': react_reports.dobro,
    'report-tables': react_reports.tables,
    'personal-settings': react_hubs.personal_settings,
    'management-settings': react_hubs.management_settings,
    'settings-locations': react_settings.locations,
    'settings-organizations': react_settings.organizations,
    'settings-organizers': react_settings.organizers,
    'settings-perks': react_settings.perks,
    'settings-letters': react_settings.letters,
    'settings-constants': react_settings.constants,
    'settings-seasons': _settings_seasons,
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
