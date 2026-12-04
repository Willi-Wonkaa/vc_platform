"""Разрешённые данные личного профиля и публичного опыта."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import floatformat
from django.urls import reverse
from django.utils.formats import date_format, localize
from django.utils.timezone import template_localtime

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_num, tg_handle, tg_username
from blog.services.position_pool import position_full_title
from blog.templatetags.custom_tags import experience_copy_data


def _experience(context, *, editable: bool) -> dict:
    experience = context['experience']
    rows = []
    for item in experience['items']:
        kind = item['kind']
        event_id, exp_id = item['event_id'], item['exp_id']
        external_or_upcoming = kind in ('external', 'upcoming')
        date = item.get('date_display') if external_or_upcoming else date_format(item['date'])
        row = {
            'id': f'{kind}-{event_id or exp_id}-{len(rows)}', 'title': item['title'],
            'href': reverse('event_detail', args=[event_id]) if event_id else '',
            'kind': kind, 'date': date or '—',
            'description': (item.get('description') if external_or_upcoming else None) or '—',
        }
        if editable and exp_id and kind == 'external':
            row.update({
                'editUrl': reverse('external_experience_edit', args=[exp_id]),
                'deleteUrl': reverse('external_experience_delete', args=[exp_id]),
            })
        rows.append(row)
    share_url = context.get('experience_share_url') if editable else None
    return {
        'total': experience['total_count'], 'rows': rows,
        'addUrl': reverse('external_experience_add') if editable else '',
        'copy': experience_copy_data(experience, share_url)
        if share_url and experience['system_event_count'] else None,
        'csrfToken': get_token(context['request']) if editable else '',
    }


def public_experience(context) -> dict:
    """Публичный экран показывает только те же имя и опыт, что и шаблон."""
    return {'name': context['target'].full_name, 'experience': _experience(context, editable=False)}


def _letters(context) -> dict | None:
    if not context.get('has_extended_access'):
        return None
    user_id = context['target'].pk
    rows = []
    for event in context.get('letters_pool', ()):
        url = reverse('letter_view', args=[user_id, event.pk])
        rows.append({
            'url': url, 'title': event.title,
            'downloadUrl': url + '?download=1' if event.letter.has_background else '',
        })
    return {
        'rows': rows,
        'downloadUrl': reverse('letters_download_all', args=[user_id])
        if context.get('has_downloadable_letters') else '',
    }


def _active_applications(context) -> list[dict] | None:
    if not context.get('show_active_applications'):
        return None
    return [{
        'id': app.pk, 'href': reverse('event_detail', args=[app.event_id]),
        'title': position_full_title(app.event), 'sortTitle': app.event.title,
        'status': app.status, 'statusLabel': 'Резерв' if app.status == 'rejected' else app.get_status_display(),
    } for app in context['active_applications']]


def _stats(user) -> list[dict]:
    return [
        {'value': fmt_num(user.total_hours), 'label': 'Часов всего'},
        {'value': fmt_num(user.season_hours), 'label': 'Часов за сезон'},
        {'value': user.total_event_count, 'label': 'Мероприятий всего'},
        {'value': user.season_event_count, 'label': 'Мероприятий за сезон'},
        {'value': user.total_shift_count, 'label': 'Смен всего'},
        {'value': user.season_shift_count, 'label': 'Смен за сезон'},
        {'value': user.external_experiences.count(), 'label': 'Внешние мероприятия'},
    ]


def own_profile(context) -> dict:
    """Поля шаблона profile_self, который вьюха выбирает для владельца."""
    user = context['target']
    progress = context['profile_completion']
    return {
        'name': user.full_name, 'telegram': tg_handle(user.telegram_username) or 'без ника',
        'minecraft': getattr(context.get('active_appearance'), 'key', '') == 'minecraft',
        'progress': {name: progress[name] for name in ('percent', 'filled', 'total')},
        'achievementCount': context['achievement_earned_count'],
        'achievementsUrl': reverse('profile_achievements', args=[user.pk]),
        'statsUrl': reverse('profile_stats', args=[user.pk]), 'editUrl': reverse('profile_edit'),
        'qrUrl': reverse('personal_qr'), 'scannerUrl': reverse('qr_scanner') if context.get('can_scan_qr') else '',
        'wishesUrl': reverse('volunteer_wishes') if context.get('can_manage_wishes') else '',
        'eventsUrl': reverse('event_list'),
        'stats': _stats(user),
        'applications': _active_applications(context),
        'experience': _experience(context, editable=True), 'letters': _letters(context),
    }


def _profile_info(context) -> dict | None:
    if not context.get('has_extended_access'):
        return None
    user = context['target']
    manager = context.get('mgr_role')
    leader = context.get('tl_role')
    return {
        'fields': [
            {'label': 'ФИО', 'value': user.full_name},
            {'label': 'Телефон', 'value': user.phone or '—'},
            {'label': 'Email', 'value': user.email or '—'},
            {'label': 'VK', 'value': user.vk_profile_url or user.VK_username or '—', 'url': user.vk_profile_url},
            {'label': 'Дата рождения', 'value': date(user.birthday) or '—'},
            {'label': 'Пол', 'value': user.get_gender_display() or '—'},
        ],
        'managerFields': {
            'churn': fmt_num(user.churn_score), 'managerSince': date(manager.assigned_at, 'd.m.Y') if manager else '',
            'leaderSince': date(leader.assigned_at, 'd.m.Y') if leader else '',
            'leaderEvents': context.get('tl_event_count', 0),
        } if context.get('is_manager') else None,
    }


def _questionnaire(user) -> list[dict]:
    return [
        {'label': 'Ссылка на вашу страницу в Инстаграме', 'value': user.instagram_profile_url or user.instagram_url or '—',
         'url': user.instagram_profile_url},
        {'label': 'Наиболее удобный способ связи', 'value': user.preferred_contacts_display or '—'},
        {'label': 'Вы могли бы помогать нам в дневное время в будни?',
         'value': user.get_weekday_daytime_available_display() or '—'},
        {'label': 'Опыт волонтёрства', 'value': user.volunteer_experience or '—'},
        {'label': 'Мотивация быть волонтёром', 'value': user.motivation or '—'},
        {'label': 'Знакомые позиции', 'value': user.familiar_positions or '—'},
        {'label': 'Выполняемые задачи', 'value': user.performed_tasks or '—'},
        {'label': 'Желание стать тим-лидером', 'value': user.get_wants_team_lead_display() or '—'},
        {'label': 'Размер футболки', 'value': user.tshirt_size or '—'},
        {'label': 'Добро.ру', 'value': f'ID {user.dobro_ru_id}' if user.dobro_ru_id else
         ('аккаунта нет' if user.dobro_ru_absent else '—')},
    ]


def _staff_comments(context) -> dict | None:
    if not context.get('can_see_comments'):
        return None
    return {
        'addUrl': reverse('profile_comment_add', args=[context['target'].pk]) if context.get('comment_form') else '',
        'rows': [{
            'id': comment.pk, 'source': comment.source_label, 'at': localize(template_localtime(comment.created_at)),
            'author': comment.author.full_name if comment.author else '', 'event': comment.event.title if comment.event else '',
            'text': comment.text,
        } for comment in context['comments']],
    }


def _profile_rows(context) -> list[dict]:
    rows = []
    for index, row in enumerate(context.get('profile_experience_rows', ())):
        app = row['application']
        rows.append({
            'id': index, 'href': reverse('event_detail', args=[row['event_id']]) if row['event_id'] else '',
            'title': row['title'], 'day': row['date_display'], 'sortDay': date(row['sort_date'], 'Y-m-d'),
            'kind': row['kind'], 'note': row['note'] or '', 'status': app.status if app else '',
            'statusLabel': app.get_status_display() if app else '', 'attendance': row['attendance_display'] or '',
            'hours': fmt_num(row['total_hours']) if app else '—', 'sortHours': float(row['total_hours']),
        })
    return rows


def _churn_rows(context) -> list[dict] | None:
    if not context.get('is_manager'):
        return None
    return [{
        'id': item.pk, 'at': date(item.created_at, 'd.m.Y H:i'), 'reason': item.get_reason_display(),
        'delta': ('+' if item.delta > 0 else '') + floatformat(item.delta, 2), 'value': fmt_num(item.new_value),
        'detail': ' · '.join(filter(None, (item.event.title if item.event else '',
                                          item.actor.full_name if item.actor else '', item.note))) or '—',
    } for item in context['churn_log']]


def staff_profile(context) -> dict:
    """Публичные и служебные поля чужого профиля с теми же флагами доступа, что у шаблона."""
    user = context['target']
    args = [user.pk]
    presence = context.get('presence')
    role = {'label': 'Волонтёр', 'tone': 'neutral'}
    permanent_url = ''
    if context.get('mgr_role'):
        role = {'label': 'Менеджер', 'tone': 'info'}
    elif context.get('tl_role'):
        role = {'label': 'Тим-лидер', 'tone': 'info'}
    elif context.get('temp_tl'):
        role = {'label': 'Тим-лидер (временный)', 'tone': 'warning'}
        permanent_url = reverse('profile_make_team_leader', args=args)

    manager = context.get('is_manager')
    blacklisted = user.status == 'blacklisted'
    shifts = context.get('application_rows') if context.get('has_extended_access') else None
    return {
        'name': user.full_name, 'telegram': tg_username(user.telegram_username), 'role': role, 'permanentUrl': permanent_url,
        'status': user.get_status_display() if manager and user.status in ('blacklisted', 'inactive') else '',
        'blacklistUrl': reverse('user_blacklist', args=args) if manager and not blacklisted else '',
        'unblacklistUrl': reverse('user_unblacklist', args=args) if manager and blacklisted else '',
        'csrfToken': get_token(context['request']) if manager or permanent_url else '',
        'minecraft': getattr(context.get('active_appearance'), 'key', '') == 'minecraft',
        'stats': _stats(user), 'achievementsUrl': reverse('profile_achievements', args=args),
        'achievementCount': context['achievement_earned_count'], 'statsUrl': reverse('profile_stats', args=args),
        'presence': {kind: {field: presence[kind][field] for field in ('active', 'title')} for kind in ('site', 'bot')}
        if presence else None,
        'technicalActions': {
            'editUrl': reverse('profile_admin_edit', args=args), 'deleteUrl': reverse('profile_admin_delete', args=args),
        } if context.get('is_tech_admin') else None,
        'applications': [{
            'url': reverse('event_detail', args=[row['event'].pk]), 'title': row['title'],
            'shifts': [{key: shift[key] for key in ('label', 'status', 'status_label', 'auto')} for shift in row['shifts']],
        } for row in shifts] if shifts is not None else None,
        'info': _profile_info(context), 'questionnaire': _questionnaire(user) if context.get('can_view_questionnaire') else None,
        'comments': _staff_comments(context), 'experience': _profile_rows(context), 'letters': _letters(context),
        'churn': _churn_rows(context),
    }


def profile_conflicts(context) -> dict:
    """Только показанные владельцу варианты разрешения его конфликтов данных."""
    request = context['request']
    return {
        'editUrl': reverse('profile_edit'), 'profileUrl': reverse('profile_detail', args=[request.user.pk]),
        'csrfToken': get_token(request),
        'rows': [{
            'id': item['conflict'].pk, 'label': item['label'], 'source': item['conflict'].source,
            'current': item['conflict'].current_value, 'proposed': item['conflict'].proposed_value,
            'choice': item.get('choice', ''), 'custom': item.get('custom', ''), 'error': item.get('error', ''),
        } for item in context['conflicts']],
    }
