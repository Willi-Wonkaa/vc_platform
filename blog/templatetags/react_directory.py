"""Read-only presentation contracts for related entities, archives and invitations.

Keep all access and data selection in the existing Django views. Use the same
formatting and status helpers as the original templates.
"""
from django.middleware.csrf import get_token
from django.template.defaultfilters import timeuntil
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_num, tg_username
from blog.templatetags.custom_tags import event_status_pill


def _text(value, default='—'):
    return str(value) if value is not None and value != '' else default


def _event_rows(events):
    rows = []
    for event in events:
        status = event_status_pill(event)
        rows.append({
            'id': event.pk,
            'href': reverse('event_detail', args=[event.pk]),
            'title': _text(event.title),
            'status': {'tone': status['pill_class'], 'label': status['label']},
        })
    return rows


def organization(context):
    org = context['organization']
    return {
        'name': _text(org.name),
        'editUrl': reverse('organization_edit', args=[org.pk]),
        'description': _text(org.description, 'Без описания'),
        'metrics': [
            {'label': 'Мероприятий', 'value': org.events_count},
            {'label': 'Волонтёров', 'value': org.volunteers_count},
            {'label': 'Смен', 'value': org.shifts_count},
        ],
        'rating': _text(fmt_num(org.internal_rating)),
        'comment': _text(org.comment),
        'events': _event_rows(context['events']),
        'organizers': [
            {'id': person.pk, 'href': reverse('organizer_detail', args=[person.pk]),
             'name': f'{person.first_name} {person.last_name}', 'phone': _text(person.phone)}
            for person in context['organizers']
        ],
    }


def organizer(context):
    person = context['organizer']
    return {
        'name': f'{person.first_name} {person.last_name}',
        'editUrl': reverse('organizer_edit', args=[person.pk]),
        'contacts': [
            {'label': 'Телефон', 'value': _text(person.phone)},
            {'label': 'Email', 'value': _text(person.email)},
            {'label': 'Telegram', 'value': _text(tg_username(person.telegram_username)), 'telegram': True},
            {'label': 'VK', 'value': _text(person.VK_username)},
            {'label': 'WhatsApp', 'value': _text(person.whatsapp)},
            {'label': 'Комментарии', 'value': _text(person.comments)},
        ],
        'organizations': [
            {'id': org.pk, 'href': reverse('organization_detail', args=[org.pk]), 'name': _text(org.name)}
            for org in context['organizations']
        ],
        'events': _event_rows(context['events']),
        'interactions': [
            {'id': log.pk, 'date': date(log.created_at), 'type': log.get_contact_type_display(),
             'author': _text(log.author.full_name if log.author else None), 'note': _text(log.note, 'без заметки')}
            for log in context['interactions']
        ],
    }


def invitations(context):
    return {
        'csrfToken': get_token(context['request']),
        'createUrl': reverse('role_invitation_create'),
        'rows': [
            {'id': item.pk, 'role': item.get_role_display(),
             'creator': _text(item.created_by.full_name if item.created_by else None),
             'expires': date(item.expires_at, 'd.m.Y H:i'), 'count': item.use_count,
             'status': 'Отозвана' if item.revoked_at else 'Действует' if item.active else 'Истекла',
             'detailUrl': reverse('role_invitation_detail', args=[item.pk]),
             'revokeUrl': reverse('role_invitation_revoke', args=[item.pk]) if item.active else ''}
            for item in context['invitations']
        ],
    }


def event_archive(context):
    return {
        'settingsUrl': reverse('settings'),
        'ttl': fmt_num(context['ttl_hours']),
        'csrfToken': get_token(context['request']),
        'rows': [
            {'id': item['group'].pk, 'name': _text(item['group'].title),
             'author': f"{item['group'].archived_by.last_name} {item['group'].archived_by.first_name}" if item['group'].archived_by else '—',
             'archived': date(item['group'].archived_at, 'd.m.Y H:i'),
             'purge': date(item['purge_at'], 'd.m.Y H:i') + ' (' + timeuntil(item['purge_at']) + ')',
             'restoreUrl': reverse('event_archive_restore', args=[item['group'].pk])}
            for item in context['items']
        ],
    }
