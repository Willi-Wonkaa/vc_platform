"""Пул заявок на мероприятие (REQ-APP-003/004).

Волонтёр подаёт заявку на мероприятие (`EventGroup`): дни + комментарий. Пул видят менеджеры
и тимлиды (в том числе временные) этого мероприятия; тимлид «забирает» дни на свою позицию —
создаётся/дополняется обычная заявка на позицию с одобренными решениями по сменам этих дней
(через `services.applications`: уведомления, пересечения, участия, агрегаты).
"""
from django.db import transaction
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger, actor
from blog.services import applications as applications_service
from blog.services import roles

logger = get_web_logger(__name__)

VIEWS = ('request', 'day')


# --- Подача ---------------------------------------------------------------

def open_days(group) -> list:
    """Даты будущих смен с открытым набором в опубликованных позициях мероприятия."""
    today = timezone.localdate()
    return sorted(set(dc.pool_open_shifts_qs(group.pk, today).values_list('day', flat=True)))


def my_request(user, group):
    return dc.get_active_pool_request(user.pk, group.pk) if user and group else None


def request_day_list(request) -> list:
    return sorted(d.day for d in request.days.all())


def submit_request(user, group, days, comment='', source='web'):
    """Подать заявку в пул (или изменить дни/комментарий существующей).
    Возвращает (request|None, код ошибки|None): not_found, blacklisted, closed, no_days, bad_days."""
    if group is None or getattr(group, 'archived_at', None):
        return None, 'not_found'
    if user.status == 'blacklisted':
        return None, 'blacklisted'
    available = set(open_days(group))
    if not available:
        return None, 'closed'
    days = set(days or [])
    if not days:
        return None, 'no_days'
    if not days <= available:
        return None, 'bad_days'
    request, created = dc.save_pool_request(user, group, days, (comment or '').strip(), source)
    logger.info('Заявка в пул %s: request=%s group=%s source=%s by=%s',
                'подана' if created else 'обновлена', request.pk, group.pk, source, actor(user))
    return request, None


def cancel_request(user, request):
    """Отмена своей заявки в пул."""
    if request is None or request.user_id != user.pk or request.status != 'active':
        return False
    dc.cancel_pool_request(request, user)
    logger.info('Заявка в пул отменена: request=%s by=%s', request.pk, actor(user))
    return True


# --- Права ----------------------------------------------------------------

def can_view_pool(user, group_id) -> bool:
    """Менеджер/тех. админ, тимлид позиции этого мероприятия, временный тимлид этого мероприятия."""
    if not user or not user.is_authenticated:
        return False
    if roles.has_manager_access(user) or roles.is_team_lead_in_event_group(user, group_id):
        return True
    return roles.is_temp_team_leader(user) and dc.event_staff_qs().filter(
        user=user, staff_role='team_lead', event__event_group_id=group_id,
    ).exclude(event__event_status='finished').exists()


def viewer_positions(user, group) -> list:
    """Позиции, на которые пользователь может «забирать»: свои (тимлид) или все (менеджер)."""
    events = dc.events_qs().filter(event_group=group).exclude(event_status='finished')
    if roles.has_manager_access(user):
        return list(events.order_by('title'))
    ids = list(dc.event_staff_qs().filter(
        user=user, staff_role='team_lead', event__event_group=group).values_list('event_id', flat=True))
    return list(events.filter(pk__in=ids).order_by('title'))


# --- Таблица --------------------------------------------------------------

def taken_label(pd) -> str:
    if pd.taken_at is None:
        return ''
    who = pd.taken_by.full_name if pd.taken_by_id else '—'
    return f'{who} → {pd.taken_event.title}' if pd.taken_event_id else who


def _day_info(pd):
    return {'id': pd.pk, 'day': pd.day, 'taken': pd.taken_at is not None, 'taken_by': pd.taken_by,
            'taken_event': pd.taken_event, 'taken_label': taken_label(pd), 'match': False}


def view_for_days(days) -> str:
    """REQ-APP-004: вид таблицы пула по фильтру дней — «по дням» по умолчанию и для одного дня,
    «по заявке» (человек одной строкой, счётчик совпавших дней) — только для нескольких дней."""
    return 'request' if len(set(days or [])) >= 2 else 'day'


def pool_rows(group, view='request', days=None, hide_taken=False, query='', viewer=None):
    """Строки таблицы пула. `view`: 'request' — строка на заявку, 'day' — на каждый день.
    `days` — выбранные даты (фильтр; в виде «по заявке» ещё и счётчик «совпало дней»)."""
    from blog.services.user_table import search_users, _age_on
    view = view if view in VIEWS else 'request'
    wanted = set(days or [])
    requests = dc.pool_requests_qs().filter(event_group=group, status='active')
    if query:
        requests = requests.filter(user__in=search_users(dc.users_qs(), query))
    requests = list(requests.order_by('created_at', 'pk'))
    stars = {}
    for row in dc.volunteer_stars_qs().filter(user_id__in=[r.user_id for r in requests]).values('user_id'):
        stars[row['user_id']] = stars.get(row['user_id'], 0) + 1
    show_churn = bool(viewer) and roles.has_manager_access(viewer)
    today = timezone.localdate()
    rows = []
    for req in requests:
        user = req.user
        base = {
            'request': req, 'user': user, 'comment': req.comment, 'source': req.source,
            'age': _age_on(user.birthday, today) if user.birthday and user.birthday <= today else None,
            'stars': stars.get(user.pk, 0), 'blacklisted': user.status == 'blacklisted',
            'churn': user.churn_score if show_churn else None,
        }
        infos = [_day_info(pd) for pd in sorted(req.days.all(), key=lambda d: d.day)]
        for info in infos:
            info['match'] = info['day'] in wanted
        if view == 'day':
            for info in infos:
                if wanted and info['day'] not in wanted:
                    continue
                if hide_taken and info['taken']:
                    continue
                rows.append({**base, 'day': info, 'days': infos, 'match': 1})
        else:
            if hide_taken and all(i['taken'] for i in infos):
                continue
            match = sum(1 for i in infos if i['match'])
            if wanted and not match:
                continue
            rows.append({**base, 'days': infos, 'match': match,
                         'free_ids': [i['id'] for i in infos if not i['taken']]})
    if view == 'request' and wanted:
        rows.sort(key=lambda r: -r['match'])
    elif view == 'day':
        rows.sort(key=lambda r: r['day']['day'])
    return rows


def pending_overview(viewer) -> list:
    """Страница «Заявки» (REQ-APP-005): мероприятия, где в пуле есть незабранные дни, —
    [{'group', 'rows', 'positions'}]; строки — по дню, без забранных дней."""
    group_ids = (dc.pool_requests_qs().filter(status='active', days__taken_at__isnull=True)
                 .values_list('event_group_id', flat=True).distinct())
    out = []
    for group in dc.event_groups_qs().filter(pk__in=list(group_ids)).order_by('title'):
        if not can_view_pool(viewer, group.pk):
            continue
        rows = pool_rows(group, 'day', hide_taken=True, viewer=viewer)
        if rows:
            out.append({'group': group, 'rows': rows, 'positions': viewer_positions(viewer, group),
                        'table_id': f'pool-table-{group.pk}'})
    return out


# --- Забрать / вернуть ----------------------------------------------------

def _position_shifts_on(event, day):
    return list(dc.event_shifts_qs().filter(event=event, day=day).order_by('start_time'))


@transaction.atomic
def take_days(viewer, group, event, pool_days):
    """«Забрать»: дни пула -> заявка на позицию `event` с одобренными решениями по её сменам
    в эти дни. Возвращает (забранные дни, код ошибки|None): forbidden, bad_position,
    already_taken, no_shifts. Дни без смен у позиции пропускаются."""
    if not can_view_pool(viewer, group.pk) or event is None or event.event_group_id != group.pk:
        return [], 'forbidden'
    if event.pk not in {e.pk for e in viewer_positions(viewer, group)}:
        return [], 'bad_position'
    free = [pd for pd in pool_days if pd.taken_at is None and pd.request.status == 'active'
            and pd.request.event_group_id == group.pk]
    if not free:
        return [], 'already_taken'
    by_user = {}
    for pd in free:
        shifts = _position_shifts_on(event, pd.day)
        if shifts:
            by_user.setdefault(pd.request.user, []).append((pd, shifts))
    if not by_user:
        return [], 'no_shifts'
    taken = []
    for user, items in by_user.items():
        shifts = [s for _, ss in items for s in ss]
        application = dc.get_user_application_for_event(user.pk, event.pk)
        if application is None:
            application = dc.create_application(
                event=event, user=user, first_name=user.first_name or '', last_name=user.last_name,
                middle_name=user.middle_name, telegram_username=user.telegram_username, phone=user.phone,
                submitted_at=timezone.now(), status='new',
            )
            dc.set_application_shifts(application, shifts)
        else:
            current = applications_service.application_shift_list(application)
            merged = {s.pk: s for s in current + shifts}
            dc.set_application_shifts(application, list(merged.values()))
        applications_service.ensure_shift_decisions(application)
        for shift in shifts:
            decision = dc.application_shift_decisions_qs().filter(application=application, shift=shift).first()
            if decision is None or decision.status != 'approved':
                applications_service.process_shift_decision(application, shift, 'approved', viewer)
        for pd, _ in items:
            dc.mark_pool_day_taken(pd, viewer, event, application)
            taken.append(pd)
    logger.info('Пул: забраны дни: group=%s event=%s days=%s by=%s', group.pk, event.pk,
                [pd.pk for pd in taken], actor(viewer))
    return taken, None


@transaction.atomic
def return_to_pool(viewer, pool_day):
    """«Вернуть в пул» — забравший тимлид или менеджер. Возвращает код ошибки или None."""
    if pool_day.taken_at is None:
        return 'not_taken'
    if not (roles.has_manager_access(viewer) or pool_day.taken_by_id == viewer.pk):
        return 'forbidden'
    application, event = pool_day.application, pool_day.taken_event
    if application is not None and event is not None:
        applications_service.remove_shifts(application, _position_shifts_on(event, pool_day.day), viewer,
                                           note='Возвращена в пул')
    dc.release_pool_day(pool_day, viewer)
    logger.info('Пул: день возвращён: day=%s by=%s', pool_day.pk, actor(viewer))
    return None
