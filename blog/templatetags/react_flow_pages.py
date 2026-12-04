"""Поля отдельных экранов подтверждений и приглашений."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import striptags
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_dt


def captcha(context) -> dict:
    """Показывает вопрос капчи. Ответ хранит серверная сессия."""
    return {
        'title': context.get('title') or 'Подтверждение', 'action': context['action_url'],
        'description': context.get('confirm_text') or '', 'question': context['captcha_question'],
        'submit': context.get('submit_label') or 'Подтвердить',
        'reason': (context.get('reason_label') or 'Причина') if context.get('reason_field') else '',
        'csrfToken': get_token(context['request']),
    }


def invitation_created(context) -> dict:
    """Ссылка приглашения выводится в ответе менеджеру, который её создал."""
    invitation = context['invitation']
    return {'role': invitation.get_role_display(), 'expires': date(invitation.expires_at, 'd.m.Y H:i'),
            'url': context['invitation_url'], 'listUrl': reverse('role_invitation_list')}


def invitation_detail(context) -> dict:
    """Видимые менеджеру сведения об использовании выбранного приглашения."""
    invitation = context['invitation']
    return {'id': invitation.pk, 'role': invitation.get_role_display(), 'rows': [{
        'id': use.pk, 'name': use.user.full_name or 'Профиль', 'userId': use.user_id,
        'url': reverse('profile_detail', args=[use.user_id]), 'date': date(use.used_at, 'd.m.Y H:i:s'),
    } for use in context['uses']]}


def invitation_status(context) -> dict:
    """Существующее сообщение о состоянии ссылки без служебных подробностей."""
    return {'message': context['invitation_message'], 'homeUrl': reverse('dashboard')}


def hard_banned(context) -> dict:
    """Нейтральный текст ответа стоп-листа, общий с ботом."""
    return {'message': striptags(context['text'])}


def approve_all(context) -> dict:
    """Готовый расчёт переполнения и адрес подтверждения операции."""
    overflow = context['overflow']
    event = context.get('event')
    return {
        'event': event.title if event else '', 'pending': context['pending_count'],
        'overflow': {key: overflow[key] for key in ('total_after', 'needed', 'extra', 'pct')},
        'action': context['confirm_action_url'], 'backUrl': context['redirect_url'], 'csrfToken': get_token(context['request']),
    }


def appearance(context) -> dict:
    """Доступные оформления, тема и текущий выбор из существующего контекст-процессора."""
    return {
        'action': reverse('appearance_update'), 'csrfToken': get_token(context['request']),
        'error': context.get('appearance_error') or '', 'appearance': context['active_appearance'].key,
        'colorTheme': context['selected_color_theme'],
        'options': [{'key': option.key, 'title': option.title, 'description': option.description}
                    for option in context['appearance_options']],
        'themes': [{'value': value, 'label': label} for value, label in context['color_theme_options']],
    }


def _close_row(event, checklist) -> dict:
    keys = (
        'no_unmarked_attendance', 'no_open_entries', 'all_days_past', 'no_pending_applications',
        'no_approved_without_user', 'has_days', 'pending_applications_count',
        'approved_without_user_count', 'ready', 'already_finished',
    )
    return {'id': event.pk, 'title': event.title, 'peopleHelped': event.people_helped,
            'checklist': {key: checklist[key] for key in keys}}


def close_position(context) -> dict:
    """Отображает готовность, рассчитанную сервером."""
    event = context['event']
    return {'row': _close_row(event, context['checklist']), 'csrfToken': get_token(context['request']),
            'backUrl': reverse('event_detail', args=[event.pk])}


def close_event_group(context) -> dict:
    """Позиции открытого мероприятия, для которых сервер подготовил проверку."""
    group = context['event_group']
    return {'title': group.title, 'csrfToken': get_token(context['request']),
            'backUrl': reverse('event_group_detail', args=[group.pk]),
            'rows': [_close_row(row['event'], row['checklist']) for row in context['rows']]}


def event_sheet(context) -> dict:
    group = context['event_group']
    link = context.get('sheet_link')

    def assignment(item):
        return {
            'id': item.pk, 'direction': item.direction.name, 'name': item.display_name,
            'position': item.position.event.title if item.position else '',
        }

    return {
        'title': group.title, 'backUrl': reverse('event_group_detail', args=[group.pk]),
        'linkUrl': reverse('event_sheet_link', args=[group.pk]), 'exportUrl': reverse('event_sheet_export', args=[group.pk]),
        'settingsUrl': reverse('google_sheets_settings'), 'csrfToken': get_token(context['request']),
        'sheet': {
            'name': link.source_name or 'Таблица смен', 'url': link.google_url,
            'synced': fmt_dt(link.synced_at) if link.synced_at else '',
            'syncUrl': reverse('event_sheet_sync', args=[group.pk]) if link.spreadsheet_id else '',
            'connected': bool(context.get('google_connection')), 'warnings': list(link.warnings or ()),
        } if link else None,
        'leaders': [{
            **assignment(item), 'bindUrl': reverse('sheet_team_leader_bind', args=[item.pk]),
            'profile': {'name': item.user.full_name, 'url': reverse('profile_detail', args=[item.user_id])} if item.user else None,
        } for item in context['sheet_leaders']],
        'responsibles': [assignment(item) for item in context['zone_responsibles']],
    }
