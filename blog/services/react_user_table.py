"""Presentation-only JSON contract for the existing manager-protected users list."""
from django.template.defaultfilters import date
from django.urls import reverse

from blog.services.formatting import fmt_num, tg_username


def table_payload(context):
    page = context['page_obj']
    rows = []
    for user in page:
        role = user.table_role
        label, tone = {
            'manager': ('Менеджер', 'info'),
            'team_lead': ('Тим-лидер', 'warning'),
            'temp_team_lead': ('Тим-лидер (временный)', 'warning'),
        }.get(role, ('Волонтёр', 'neutral'))
        rows.append({
            'id': user.pk, 'href': reverse('profile_detail', args=[user.pk]),
            'last': user.last_name or '', 'first': user.first_name or '',
            'middle': user.middle_name or '', 'age': user.table_age,
            'role': role, 'roleLabel': label, 'roleTone': tone,
            'blacklisted': user.status == 'blacklisted',
            'telegram': tg_username(user.telegram_username),
            'contacts': user.preferred_contacts_display or '',
            'lastDay': date(user.last_attended_day, 'd.m.y') or '—',
            'lastDaySort': date(user.last_attended_day, 'Y-m-d'),
            'hours': float(user.total_hours or 0),
            'hoursDisplay': f'{fmt_num(user.season_hours)} / {fmt_num(user.total_hours)}',
            'events': user.total_event_count,
            'eventsDisplay': f'{user.season_event_count} / {user.total_event_count}',
            'shiftsDisplay': f'{user.season_shift_count} / {user.total_shift_count}',
        })
    return {
        'rows': rows, 'total': page.paginator.count,
        'nextPage': page.next_page_number() if page.has_next() else None,
        'query': context['search_query'], 'role': context['search_role'],
    }
