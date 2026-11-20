"""Дашборд дня (REQ-EVT-006) и общий список (REQ-EVT-007) мероприятия. Логика и ACL —
blog/services/event_day_dashboard.py; здесь только разбор входа и рендер."""
import datetime

from ._common import *  # noqa: F401,F403
from blog.services import event_day_dashboard as edd


def _parse_day(raw):
    try:
        return datetime.date.fromisoformat((raw or '').strip())
    except ValueError:
        return None


@login_required
def event_group_dashboard(request, group_id):
    group = get_object_or_404(dc.event_groups_qs(), pk=group_id)
    today = timezone.localdate()
    day = _parse_day(request.GET.get('day')) or today
    if not edd.can_view_group_dashboard(request.user, group, day):
        raise PermissionDenied
    dashboard = edd.day_dashboard(group, day)
    return render(request, 'blog/event_group_dashboard.html', {
        'event_group': group, 'day': day, 'today': today, 'dashboard': dashboard,
        'chart_data': edd.chart_payload(dashboard),
        'quick_days': [(today - datetime.timedelta(days=1), 'Вчера'), (today, 'Сегодня'), (today + datetime.timedelta(days=1), 'Завтра')],
        'group_days': edd.group_days(group),
    })


@login_required
def event_group_roster(request, group_id):
    group = get_object_or_404(dc.event_groups_qs(), pk=group_id)
    if not edd.can_view_group_dashboard(request.user, group):
        raise PermissionDenied
    return render(request, 'blog/event_group_roster.html', {
        'event_group': group, 'roster': edd.group_roster(group), 'today': timezone.localdate(),
        'show_phone': edd.can_see_roster_phones(request.user, group),
    })
