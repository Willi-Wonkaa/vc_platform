"""REQ-EVT-006 «Дашборд дня» и REQ-EVT-007 «Общий список» мероприятия.

Источники — те же, что у «Ситуации» позиции (position_stats, REQ-EVT-005): одобренные решения
по сменам, явка (участие `attended` или вход в ShiftAttendance), выдачи приёмов пищи по слотам
(handouts.meal_slots_map). Всё — фиксированным числом запросов на мероприятие/день, без N+1,
только через контроллер."""
from data_base import data_controller as dc
from blog.services import hq
from blog.services.handouts import meal_slots_map
from blog.services.requirements import age_of
from blog.services.roles import has_manager_access, is_team_lead_in_event_group

def _authenticated(user):
    return bool(user and getattr(user, 'is_authenticated', False))


def _is_group_team_lead(user, group_id):
    """Тимлид позиции этого мероприятия — постоянный или временный (REQ-ROLE-001)."""
    return dc.event_staff_qs().filter(event__event_group_id=group_id, user=user, staff_role='team_lead').exists()


def can_view_group_dashboard(user, group, day=None) -> bool:
    """Менеджер/техадмин, тимлиды (в т.ч. временные) позиций мероприятия, штаб сегодня или в day."""
    if not _authenticated(user):
        return False
    if has_manager_access(user) or _is_group_team_lead(user, group.pk):
        return True
    if hq.is_hq(user, group.pk):
        return True
    return bool(day) and hq.is_hq(user, group.pk, day)


def can_see_roster_phones(user, group) -> bool:
    """Телефоны в общем списке: менеджер/техадмин, штаб, постоянные тимлиды функций мероприятия.

    Временный тимлид вне своей позиции — волонтёр (REQ-ROLE-001), телефонов не видит."""
    if not _authenticated(user):
        return False
    return has_manager_access(user) or is_team_lead_in_event_group(user, group.pk) or hq.is_hq(user, group.pk)


def _pct(part, whole):
    return round(part * 100 / whole) if whole else 0


def _function_names(event_ids):
    """{event_id: название функции} одним запросом (первая связь kind='function')."""
    names = {}
    for event_id, name in (dc.event_category_maps_qs().filter(event_id__in=event_ids, category__kind='function')
                           .order_by('pk').values_list('event_id', 'category__name')):
        names.setdefault(event_id, name)
    return names


def _labels(events):
    """Подпись позиции — название функции (иначе позиции); совпадения уточняются названием позиции."""
    names = _function_names([e.pk for e in events])
    labels = {e.pk: names.get(e.pk) or e.title for e in events}
    seen = {}
    for label in labels.values():
        seen[label] = seen.get(label, 0) + 1
    for event in events:
        if seen[labels[event.pk]] > 1 and event.title and event.title != labels[event.pk]:
            labels[event.pk] = f'{labels[event.pk]} · {event.title}'
    return labels


def _presence(shift_ids):
    """(approved, arrived, meals) по сменам: {shift_id: {user_id}}, {(shift_id, user_id)}, {(shift_id, user_id): {slot_id}}."""
    approved = {}
    for shift_id, user_id in (dc.application_shift_decisions_qs().filter(shift_id__in=shift_ids, status='approved')
                              .exclude(application__status='cancelled').values_list('shift_id', 'application__user_id')):
        approved.setdefault(shift_id, set()).add(user_id)
    arrived = set(dc.participations_qs().filter(event_day_id__in=shift_ids, status='attended').values_list('event_day_id', 'user_id'))
    arrived |= set(dc.shift_attendance_qs().filter(shift_id__in=shift_ids, entered_at__isnull=False).values_list('shift_id', 'user_id'))
    meals = {}
    for shift_id, user_id, slot_id in dc.shift_meals_qs().filter(shift_id__in=shift_ids).values_list('shift_id', 'user_id', 'slot_id'):
        meals.setdefault((shift_id, user_id), set()).add(slot_id)
    return approved, arrived, meals


def day_dashboard(group, day) -> dict:
    """{'functions': [строка на позицию со сменами в day], 'total': итог по людям}.

    Строка: label, expected (одобрено на смены дня), arrived, ate (≥1 приём пищи), to_feed
    (пришли, но не ели), meals [{title, ate}] — по названиям приёмов пищи смен дня."""
    shifts = list(dc.event_shifts_qs().filter(event__event_group=group, day=day).select_related('event')
                  .order_by('event_id', 'start_time'))
    shift_ids = [s.pk for s in shifts]
    events = list({s.event_id: s.event for s in shifts}.values())
    labels = _labels(events)
    approved, arrived_pairs, meals = _presence(shift_ids)
    slots = meal_slots_map(shift_ids)
    slot_titles = {slot['id']: slot['title'] for rows in slots.values() for slot in rows if slot['id']}

    rows, all_expected, all_arrived, all_ate = [], set(), set(), set()
    for event in events:
        own = [s for s in shifts if s.event_id == event.pk]
        expected, arrived, ate, meal_counts = set(), set(), set(), {}
        for shift in own:
            for title in (slot['title'] for slot in slots[shift.pk]):
                meal_counts.setdefault(title, set())
            for user_id in approved.get(shift.pk, ()):
                expected.add(user_id)
                if (shift.pk, user_id) in arrived_pairs:
                    arrived.add(user_id)
                got = meals.get((shift.pk, user_id), set())
                if got:
                    ate.add(user_id)
                for slot_id in got:
                    meal_counts.setdefault(slot_titles.get(slot_id, 'Обед'), set()).add(user_id)
        rows.append({'event_id': event.pk, 'label': labels[event.pk], 'shifts': own,
                     'expected': len(expected), 'arrived': len(arrived), 'ate': len(ate),
                     'to_feed': len(arrived - ate),
                     'meals': [{'title': t, 'ate': len(u)} for t, u in meal_counts.items()]})
        all_expected |= expected
        all_arrived |= arrived
        all_ate |= ate
    rows.sort(key=lambda r: r['label'].casefold())
    total = {'expected': len(all_expected), 'arrived': len(all_arrived), 'ate': len(all_ate),
             'to_feed': len(all_arrived - all_ate)}
    total['arrived_pct'] = _pct(total['arrived'], total['expected'])
    total['ate_pct'] = _pct(len(all_ate & all_arrived), total['arrived'])
    return {'functions': rows, 'total': total}


def chart_payload(dashboard) -> dict:
    """Данные для `json_script` графика: только примитивы."""
    return {'functions': [{'id': r['event_id'], 'label': r['label'], 'expected': r['expected'], 'arrived': r['arrived'],
                           'ate': r['ate'], 'meals': r['meals']} for r in dashboard['functions']]}


def group_days(group):
    return sorted(set(dc.event_shifts_qs().filter(event__event_group=group).values_list('day', flat=True)))


def group_roster(group) -> dict:
    """{'days': [дни смен], 'rows': [{'user', 'age', 'cells': [{'day', 'entries': [{label, shift, arrived, ate, meals_total, meals}]}]}]}.

    Строка — человек с одобренной сменой мероприятия; ячейка дня — его смены в этот день."""
    shifts = list(dc.event_shifts_qs().filter(event__event_group=group).select_related('event').order_by('day', 'start_time'))
    shift_by_id = {s.pk: s for s in shifts}
    shift_ids = list(shift_by_id)
    labels = _labels(list({s.event_id: s.event for s in shifts}.values()))
    days = sorted({s.day for s in shifts})
    approved, arrived_pairs, meals = _presence(shift_ids)
    slots = meal_slots_map(shift_ids)
    user_ids = set().union(*approved.values()) if approved else set()
    users = list(dc.users_qs().filter(pk__in=user_ids).order_by('last_name', 'first_name', 'pk'))
    by_user = {}
    for shift_id, people in approved.items():
        for user_id in people:
            by_user.setdefault(user_id, []).append(shift_by_id[shift_id])
    day_index = {d: i for i, d in enumerate(days)}
    rows = []
    for user in users:
        cells = [{'day': d, 'entries': []} for d in days]
        for shift in sorted(by_user.get(user.pk, []), key=lambda s: s.start_time):
            got = meals.get((shift.pk, user.pk), set())
            shift_slots = slots[shift.pk]
            cells[day_index[shift.day]]['entries'].append({
                'label': labels[shift.event_id], 'shift': shift, 'event_id': shift.event_id,
                'arrived': (shift.pk, user.pk) in arrived_pairs,
                'ate': len(got), 'meals_total': max(len(shift_slots), len(got)),
                'meals': [{'title': s['title'], 'checked': s['id'] in got or (s['id'] is None and bool(got))} for s in shift_slots],
            })
        rows.append({'user': user, 'age': age_of(user.birthday), 'cells': cells})
    return {'days': days, 'rows': rows}
