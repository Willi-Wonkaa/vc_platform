"""REQ-EVT-005: блок «Ситуация» на странице позиции — набор, явка, питание, значки.

Видят менеджер, тимлид позиции (в т.ч. временный) и штаб этого дня. Данные — пятью
запросами на всю позицию (без N+1), только через контроллер."""
from data_base import data_controller as dc
from blog.services import hq
from blog.services.roles import can_process_applications


def can_view_position_stats(user, event) -> bool:
    return can_process_applications(user, event.id) or hq.is_hq(user, event.event_group_id)


def _pct(part, whole):
    return round(part * 100 / whole) if whole else 0


def position_stats(event, shifts, slots_by_shift) -> dict:
    """{'shifts': [строка на смену], 'total': строка итога по позиции}.

    Строка: needed, approved, new, arrived (одобренные, у кого участие attended либо вход в
    ShiftAttendance), on_shift (вход есть, выхода нет), badges (значок у пришедших),
    meals [{title, issued, pct}] — выдано по приёмам пищи (pct — от пришедших)."""
    decisions = dc.application_shift_decisions_qs().filter(shift__event=event).exclude(
        application__status='cancelled').values_list('shift_id', 'status', 'application__user_id')
    approved, new_count = {}, {}
    for shift_id, status, user_id in decisions:
        if status == 'approved':
            approved.setdefault(shift_id, set()).add(user_id)
        elif status == 'new':
            new_count[shift_id] = new_count.get(shift_id, 0) + 1
    attended = {}
    for shift_id, user_id in dc.participations_qs().filter(event_day__event=event, status='attended').values_list('event_day_id', 'user_id'):
        attended.setdefault(shift_id, set()).add(user_id)
    entered, inside = {}, {}
    for shift_id, user_id, exited_at in dc.shift_attendance_qs().filter(
            shift__event=event, entered_at__isnull=False).values_list('shift_id', 'user_id', 'exited_at'):
        entered.setdefault(shift_id, set()).add(user_id)
        if exited_at is None:
            inside.setdefault(shift_id, set()).add(user_id)
    issued = {}
    for shift_id, slot_id, user_id in dc.shift_meals_qs().filter(shift__event=event).values_list('shift_id', 'slot_id', 'user_id'):
        issued.setdefault((shift_id, slot_id), set()).add(user_id)
    badge_users = set(dc.event_badges_qs().filter(event_group_id=event.event_group_id).values_list('user_id', flat=True)) if event.event_group_id else set()

    rows, all_approved, all_arrived, all_inside, all_badges = [], set(), set(), set(), set()
    meal_totals = {}
    for shift in shifts:
        ok = approved.get(shift.pk, set())
        arrived = ok & (attended.get(shift.pk, set()) | entered.get(shift.pk, set()))
        here = inside.get(shift.pk, set())
        meals = []
        for slot in slots_by_shift[shift.pk]:
            count = len(issued.get((shift.pk, slot['id']), set()))
            meals.append({'title': slot['title'], 'issued': count, 'pct': _pct(count, len(arrived))})
            meal_totals[slot['title']] = meal_totals.get(slot['title'], 0) + count
        rows.append({'shift': shift, 'needed': shift.volunteer_needed, 'approved': len(ok), 'new': new_count.get(shift.pk, 0),
                     'arrived': len(arrived), 'arrived_pct': _pct(len(arrived), len(ok)), 'on_shift': len(here),
                     'badges': len(arrived & badge_users), 'meals': meals,
                     'approved_pct': _pct(len(ok), shift.volunteer_needed) if shift.volunteer_needed else 100})
        all_approved |= ok
        all_arrived |= arrived
        all_inside |= here
    total = {'needed': sum(r['needed'] for r in rows), 'approved': sum(r['approved'] for r in rows),
             'new': sum(r['new'] for r in rows), 'people': len(all_approved),
             'arrived': len(all_arrived), 'arrived_pct': _pct(len(all_arrived), len(all_approved)),
             'on_shift': len(all_inside), 'badges': len(all_arrived & badge_users),
             'meals': [{'title': t, 'issued': c} for t, c in meal_totals.items()]}
    total['approved_pct'] = _pct(total['approved'], total['needed']) if total['needed'] else 100
    return {'shifts': rows, 'total': total}
