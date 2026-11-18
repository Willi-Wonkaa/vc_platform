"""Сводка о волонтёре для принятия решения по заявке (тимлид, менеджер) — REQ-TL-001.

Одна функция для бота и сайта: статус, риск неявки, звёзды, опыт (мероприятия / смены /
часы — всего и за сезон), неявки без предупреждения, внешний опыт, последние мероприятия.
"""
from data_base import data_controller as dc

RECENT_LIMIT = 3


def volunteer_summary(user) -> dict:
    from blog.services.stars import star_counts
    parts = dc.participations_qs().filter(user=user)
    recent, seen = [], set()
    for p in (parts.filter(status='attended').select_related('event_day__event__event_group')
              .order_by('-event_day__day')[:30]):
        ev = p.event_day.event
        title = ev.event_group.title if ev.event_group_id else ev.title
        if title not in seen:
            seen.add(title)
            recent.append(title)
        if len(recent) >= RECENT_LIMIT:
            break
    external = list(user.external_experiences.order_by('-date').values_list('title', flat=True)[:RECENT_LIMIT])
    return {
        'status': user.get_status_display(),
        'blacklisted': user.status == 'blacklisted',
        'churn': round(float(user.churn_score or 0), 2),
        'stars': star_counts([user.id]).get(user.id, 0),
        'events_total': user.total_event_count, 'events_season': user.season_event_count,
        'shifts_total': user.total_shift_count, 'shifts_season': user.season_shift_count,
        'hours_total': user.total_hours, 'hours_season': user.season_hours,
        'no_shows': parts.filter(status='absent_unexcused').count(),
        'external_count': user.external_experiences.count(),
        'external': external,
        'recent_events': recent,
        'birthday': user.birthday,
    }


def summary_line(s) -> str:
    """Короткая строка для карточки заявки в боте."""
    from tg_bot.templates_loader import render
    from blog.services.formatting import fmt_num
    return render('team_leader/summary_line', flag='⛔ В блэклисте · ' if s['blacklisted'] else '',
                  events=s['events_total'], shifts=s['shifts_total'], hours=fmt_num(s['hours_total']),
                  stars=s['stars'], churn=fmt_num(s['churn']), no_shows=s['no_shows'])


def summary_block(s) -> str:
    """Полная сводка по кнопке «Профиль» в боте."""
    from tg_bot.templates_loader import render
    from blog.services.formatting import fmt_num
    from blog.services.requirements import age_of
    age = age_of(s['birthday']) if s['birthday'] else None
    return render(
        'team_leader/summary_block', status=s['status'], churn=fmt_num(s['churn']), stars=s['stars'],
        events_total=s['events_total'], events_season=s['events_season'],
        shifts_total=s['shifts_total'], shifts_season=s['shifts_season'],
        hours_total=fmt_num(s['hours_total']), hours_season=fmt_num(s['hours_season']),
        no_shows=s['no_shows'], age=f'{age} лет' if age is not None else 'не указан',
        recent=', '.join(s['recent_events']) or '—',
        external=(', '.join(s['external']) + (f' и ещё {s["external_count"] - len(s["external"])}'
                                              if s['external_count'] > len(s['external']) else ''))
        if s['external'] else '—',
    )
