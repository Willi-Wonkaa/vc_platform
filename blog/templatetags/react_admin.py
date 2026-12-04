"""Разрешённые данные технических экранов."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import timeuntil
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.services.formatting import tg_username


def account_archive(context) -> dict:
    return {
        'backUrl': reverse('settings'), 'csrfToken': get_token(context['request']), 'days': context['ttl_days'],
        'rows': [{
            'id': item.pk, 'name': item.full_name or '', 'userId': item.user_id, 'count': item.objects_count,
            'telegram': tg_username(item.telegram_username), 'phone': item.phone or '—',
            'deletedBy': item.deleted_by_name or '—', 'reason': item.reason or '—',
            'deleted': date(item.deleted_at, 'd.m.Y H:i'), 'purge': date(item.purge_at, 'd.m.Y'),
            'remaining': timeuntil(item.purge_at), 'restore': reverse('account_archive_restore', args=[item.pk]),
        } for item in context['items']],
    }


def account_merge(context) -> dict:
    preview = context.get('preview')
    payload = {'backUrl': reverse('settings'), 'url': reverse('account_merge_admin'),
               'csrfToken': get_token(context['request']), 'preview': None}
    if not preview:
        return payload

    def account(key):
        user = preview[key]
        return {'id': user.pk, 'name': user.full_name, 'url': reverse('profile_detail', args=[user.pk]),
                'telegram': tg_username(user.telegram_username), 'history': preview['history'][key]}

    payload['preview'] = {
        'target': account('target'), 'source': account('source'), 'fresher': preview['fresher'].pk,
        'first': context['first'].pk, 'second': context['second'].pk, 'question': context['captcha_question'],
        'rows': [
            {'label': row['field'], 'target': str(row['target'] or '—'), 'source': str(row['source'] or '—'),
             'result': str(row['result'] or '—'), 'same': row['same']} for row in preview['fields']
        ],
    }
    return payload


def _port_row(port) -> dict:
    last = port['last']
    return {
        'id': port['port'], 'alive': port['alive'], 'stage': port.get('stage_label') or '',
        'since': date(port['since'], 'd.m H:i'), 'uptime': {key: port['uptime'][key] for key in ('1h', '24h', '7d')},
        'last': {'slow': last.slow, 'time': date(last.checked_at, 'H:i:s'), 'total': last.total_ms} if last else None,
        'steps': [{key: step[key] for key in ('key', 'label', 'ms', 'slow')} for step in port['steps']],
        'hours': [{'hour': date(hour['hour'], 'd.m H:00'), 'pct': hour['pct'], 'count': hour['n']} for hour in port['hours']],
        'failures': [{'label': stage['label'], 'count': stage['n']} for stage in port['fail_stages']],
        'changes': [{'date': date(change['at'], 'd.m H:i'), 'ok': change['ok'], 'stage': change['stage']}
                    for change in port['changes']],
    }


def ports(context) -> dict:
    return {'backUrl': reverse('tech_special'), 'target': context['target'] or '',
            'ports': [_port_row(port) for port in context['ports']]}


def notifications(context) -> dict:
    return {
        'backUrl': reverse('tech_special'), 'url': reverse('tech_notifications'),
        'sendUrl': reverse('tech_notifications_send'), 'cancelUrl': reverse('tech_notifications_cancel'),
        'addUrl': reverse('tech_notifications_add'), 'csrfToken': get_token(context['request']),
        'preselect': context['user_preselect'], 'kind': context['kind'], 'kinds': list(context['kinds']),
        'history': context['history'], 'total': context['total'],
        'more': '?' + context['more_query'] if context['has_more'] else '',
        'today': date(context['now_local'], 'Y-m-d'), 'time': date(context['now_local'], 'H:i'),
        'rows': [{
            'id': index, 'when': item.when_label, 'sortWhen': date(item.when, 'c'),
            'name': item.user.full_name if item.user else '', 'chat': '' if item.user else item.chat_id,
            'sortName': f'{item.user.last_name} {item.user.first_name}' if item.user else item.chat_id,
            'kind': item.kind_label, 'shortText': item.short_text, 'fullText': item.full_text,
            'queued': item.queued_label, 'sortQueued': date(item.queued_at, 'c'),
            'status': item.status_label, 'tone': item.status_pill, 'error': item.error, 'source': item.source,
            'sendKey': item.key if item.can_send_now else '', 'cancelId': item.outbox_id if item.can_cancel else None,
        } for index, item in enumerate(context['items'])],
    }


def analytics(context) -> dict:
    return {'journeysUrl': reverse('analytics_journeys'), 'logsUrl': reverse('analytics_log_download', args=['web'])}


def journeys(context) -> dict:
    return {
        'backUrl': reverse('analytics_dashboard'), 'graphUrl': reverse('analytics_journey_data'),
        'personUrl': reverse('analytics_journey_person'), 'refreshUrl': reverse('analytics_journey_refresh'),
        'roles': list(context['journey_roles']), 'defaultRoles': list(context['journey_default_roles']),
        'sources': list(context['journey_sources']), 'defaultSources': list(context['journey_default_sources']),
        'gaps': list(context['journey_gaps']), 'defaultGap': context['journey_default_gap'],
    }
