"""Presentation contracts for REQ-EVT-006/007; existing service owns ACL and counts."""
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_time, tg_username
from blog.templatetags.custom_tags import pie_chart


def _text(value):
    return str(value) if value is not None else ''


def roster(context):
    group = context['event_group']
    data = context['roster']
    show_phone = bool(context['show_phone'])
    rows = []
    for item in data['rows']:
        user = item['user']
        row = {
            'id': user.pk,
            'last': _text(user.last_name),
            'first': _text(user.first_name),
            'age': item['age'],
            'telegram': tg_username(user.telegram_username),
            'cells': [],
        }
        search = [row['last'], row['first'], _text(user.telegram_username)]
        # Never serialize a hidden phone, including sort/search values.
        if show_phone:
            row['phone'] = _text(user.phone)
            search.append(row['phone'])
        for cell in item['cells']:
            entries = []
            for entry in cell['entries']:
                shift = entry['shift']
                search.append(entry['label'])
                entries.append({
                    'id': shift.pk,
                    'label': entry['label'],
                    'href': reverse('event_detail', args=[entry['event_id']]),
                    'start': fmt_time(shift.start_time), 'end': fmt_time(shift.end_time),
                    'arrived': entry['arrived'], 'ate': entry['ate'],
                    'total': entry['meals_total'],
                    'mealTitle': '; '.join(
                        m['title'] + ': ' + ('выдано' if m['checked'] else 'нет')
                        for m in entry['meals']
                    ),
                })
            row['cells'].append(entries)
        row['searchText'] = ' '.join(search)
        rows.append(row)
    return {
        'groupTitle': group.title,
        'groupUrl': reverse('event_group_detail', args=[group.pk]),
        'dashboardUrl': reverse('event_group_dashboard', args=[group.pk]),
        'showPhone': show_phone,
        'days': [{'id': d.isoformat(), 'label': date(d, 'd.m D'),
                  'short': date(d, 'd.m'), 'today': d == context['today']} for d in data['days']],
        'rows': rows,
    }


def dashboard(context):
    group = context['event_group']
    day = context['day']
    data = context['dashboard']
    total = data['total']
    # Pie chart HTML originates only from the existing trusted template tag.
    pies = [
        str(pie_chart('Явка: пришли из ожидаемых', 'Пришли', total['arrived'],
                      'Ещё нет', total['expected'], 'arrived')),
        str(pie_chart('Питание: поели из пришедших', 'Поели', total['ate'],
                      'Не поели', total['arrived'], 'ate')),
    ]
    return {
        'groupTitle': group.title,
        'groupUrl': reverse('event_group_detail', args=[group.pk]),
        'rosterUrl': reverse('event_group_roster', args=[group.pk]),
        'day': day.isoformat(), 'dayLabel': date(day, 'd.m.Y, l'),
        'quickDays': [{'day': d.isoformat(), 'label': label, 'active': d == day}
                      for d, label in context['quick_days']],
        'groupDays': [{'day': d.isoformat(), 'label': date(d, 'd.m'), 'active': d == day}
                      for d in context['group_days']],
        'metrics': [
            {'label': label, 'value': total[key], 'hint': hint}
            for key, label, hint in (
                ('expected', 'Ожидается', 'одобрены на смены дня'),
                ('arrived', 'Пришли', 'чек-ин или явка'),
                ('ate', 'Поели', 'хотя бы один приём пищи'),
                ('to_feed', 'Осталось покормить', 'пришли, но не ели'),
            )
        ],
        'pieHtml': pies,
        'chart': context['chart_data'],
        'rows': [
            {'id': row['event_id'], 'label': row['label'],
             'url': reverse('event_detail', args=[row['event_id']]),
             'expected': row['expected'], 'arrived': row['arrived'],
             'ate': row['ate'], 'toFeed': row['to_feed'],
             'meals': ' · '.join(f"{m['title']} {m['ate']}" for m in row['meals'])}
            for row in data['functions']
        ],
    }
