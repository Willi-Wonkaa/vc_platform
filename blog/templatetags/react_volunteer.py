"""Разрешённые данные личного профиля и публичного опыта."""

from django.middleware.csrf import get_token
from django.urls import reverse
from django.utils.formats import date_format

from blog.services.formatting import fmt_num, tg_handle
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
        'stats': [
            {'value': fmt_num(user.total_hours), 'label': 'Часов всего'},
            {'value': fmt_num(user.season_hours), 'label': 'Часов за сезон'},
            {'value': user.total_event_count, 'label': 'Мероприятий всего'},
            {'value': user.season_event_count, 'label': 'Мероприятий за сезон'},
            {'value': user.total_shift_count, 'label': 'Смен всего'},
            {'value': user.season_shift_count, 'label': 'Смен за сезон'},
            {'value': user.external_experiences.count(), 'label': 'Внешние мероприятия'},
        ],
        'applications': _active_applications(context),
        'experience': _experience(context, editable=True), 'letters': _letters(context),
    }
