"""Отображение страницы сканера. Токены и результаты чтения выдаёт только QR-сервис."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import floatformat
from django.urls import reverse

from blog.templatetags.react_formatting import date


def scanner(context) -> dict:
    """Возвращает идентификатор оператора и видимые ему назначения."""
    request = context['request']
    grants = None
    if context.get('is_manager'):
        grants = {
            'addUrl': reverse('qr_scanner_grant'),
            'rows': [{
                'label': f'{grant.user.full_name} — {grant.event_group.title}',
                'revokeUrl': reverse('qr_scanner_revoke', args=[grant.pk]),
            } for grant in context['scanner_grants']],
        }
    return {'operatorId': request.user.pk, 'grants': grants, 'csrfToken': get_token(request)}


def _shift(shift):
    event = shift.event
    return {
        'id': shift.pk, 'name': event.title, 'group': event.event_group.title if event.event_group else '',
        'url': reverse('event_detail', args=[event.pk]),
        'start': date(shift.start_time, 'd.m.Y H:i'), 'end': date(shift.end_time, 'd.m.Y H:i'),
        'endTime': date(shift.end_time, 'H:i'),
    }


def _attendance(attendance):
    return {
        'in': date(attendance.entered_at, 'H:i'), 'out': date(attendance.exited_at, 'H:i'),
        'entered': date(attendance.entered_at, 'd.m.Y H:i:s'), 'exited': date(attendance.exited_at, 'd.m.Y H:i:s'),
    } if attendance else {'in': '', 'out': '', 'entered': '', 'exited': ''}


def result(context) -> dict:
    """Только поля карточки участника и данные текущей сессии сканирования."""
    user = context['scanned_user']
    last = context.get('last_attendance')
    return {
        'ticket': context['scan_ticket'], 'time': date(context['scanned_at'], 'c'),
        'timeLabel': date(context['scanned_at'], 'H:i:s'), 'suggested': context.get('suggested_entry_shift'),
        'name': user.full_name, 'avatar': (user.first_name or '')[:1] + (user.last_name or '')[:1],
        'profileUrl': reverse('profile_detail', args=[user.pk]), 'shirt': user.tshirt_size or 'не указан',
        'notice': context.get('scan_notice') or '',
        'last': {'shift': _shift(last.shift), **_attendance(last)} if last else None,
        'shifts': [{
            **_shift(row['shift']), **_attendance(row['attendance']), 'canMark': row['can_mark'],
            'meals': [{'id': cell['slot'].get('id'), 'name': cell['slot']['title'], 'checked': cell['checked']}
                      for cell in row['meal_cells']],
        } for row in context['shift_rows']],
        'badges': [{'id': row['shift'].pk, 'name': row['group'].title,
                    'checked': bool(row['badge']), 'canMark': row['can_mark']} for row in context['badge_rows']],
        'enrollment': [_shift(shift) for shift in context['enrollment_shifts']],
        'leadMinutes': floatformat(context['checkin_lead_minutes'], '-1'),
    }
