"""Presentation-only contracts for personal statistics and account linking."""
from django.middleware.csrf import get_token
from django.urls import reverse

from blog.services.formatting import fmt_num


def _stat(card):
    if not card:
        return None
    favourite = card.get('favourite_category')
    return {
        'title': card['title'], 'subtitle': card['subtitle'], 'empty': bool(card['empty']),
        'numbers': [
            {'value': fmt_num(card.get('hours', 0)), 'label': 'часов'},
            {'value': card.get('events', 0), 'label': 'меро'},
            {'value': card.get('people_helped', 0), 'label': 'людям помог'},
            {'value': card.get('categories', 0), 'label': 'категорий'},
            {'value': card.get('organizations', 0), 'label': 'организаций'},
        ],
        'favourite': {'name': favourite['name'], 'events': favourite['events']} if favourite else None,
        'fastest': card.get('fastest_application_minutes'),
    }


def profile_stats(context):
    target = context['target']
    return {
        'title': 'Моя статистика' if context.get('is_owner') else f'Статистика: {target.full_name}',
        'profileUrl': reverse('profile_detail', args=[target.pk]),
        'minecraft': getattr(context.get('active_appearance'), 'key', None) == 'minecraft',
        'season': _stat(context.get('season')),
        'months': [_stat(card) for card in context.get('months', ())],
    }


def account_link(context):
    # The Telegram deep-link is already present in the original page. Never
    # include the submitted password, credential record or any other token.
    known = bool(context.get('known_account'))
    return {
        'knownAccount': known,
        'botUsername': context.get('bot_username') or '',
        'chosenLogin': context.get('chosen_login') or '' if known else '',
        'webLoginUrl': context.get('weblogin_url') or '' if known else '',
        'registerUrl': reverse('register'),
        'dashboardUrl': reverse('dashboard'),
        'verifyUrl': '' if known else reverse('verify_telegram_start'),
        'csrfToken': '' if known else get_token(context['request']),
    }


def achievements(context):
    """Only the existing achievement presentation groups; no recalculation."""
    from blog.services.formatting import fmt_date
    target = context['target']
    groups = []
    for group in context.get('achievement_groups', ()):
        items = []
        for card in group['items']:
            items.append({
                'title': card['title'], 'step': card.get('step_label') or '',
                'icon': card['icon'], 'description': card['description'],
                'tierClass': card['tier_class'], 'tier': card['tier_name'],
                'earned': bool(card['earned']),
                'date': fmt_date(card['earned_at']) if card.get('earned_at') else '',
                'percent': card.get('holders_percent'), 'holders': card.get('holders_count'),
            })
        groups.append({'title': group['group'], 'items': items})
    return {
        'title': 'Мои достижения' if context.get('is_owner') else f'Достижения: {target.full_name}',
        'profileUrl': reverse('profile_detail', args=[target.pk]),
        'minecraft': getattr(context.get('active_appearance'), 'key', None) == 'minecraft',
        'earned': context['earned_count'], 'total': context['total_count'], 'groups': groups,
    }
