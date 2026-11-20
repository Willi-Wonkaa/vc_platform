"""Общие операции выдачи для QR и таблицы позиции; данные только через контроллер."""
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404
from django.utils import timezone
from data_base import data_controller as dc
from blog.services.roles import can_process_applications


MAX_MEAL_SLOTS = 8
DEFAULT_MEAL_TITLE = 'Обед'


def meal_slots_map(shift_ids):
    """{shift_id: [{'id', 'title'}]} одним запросом; у смены без слотов — виртуальный «Обед» (id=None)."""
    ids = list(shift_ids)
    result = {sid: [] for sid in ids}
    for slot in dc.shift_meal_slots_qs().filter(shift_id__in=ids):
        result[slot.shift_id].append({'id': slot.pk, 'title': slot.title})
    for slots in result.values():
        if not slots:
            slots.append({'id': None, 'title': DEFAULT_MEAL_TITLE})
    return result


def _resolve_slot(shift, slot_id):
    """Слот выдачи: явный (проверка принадлежности смене) либо «Обед» по умолчанию."""
    if slot_id in (None, ''):
        return dc.default_meal_slot(shift)
    try:
        slot = dc.shift_meal_slots_qs().filter(pk=int(slot_id), shift=shift).first()
    except (TypeError, ValueError):
        slot = None
    if not slot:
        raise ValidationError('Такого приёма пищи нет у этой смены.')
    return slot


def change_handout(user, shift, operator, kind, checked, at, slot_id=None):
    """Применить состояние выдачи после проверки вызывающим сервисом участия и ACL.

    Для kind='lunch' slot_id — приём пищи смены (REQ-EVT-004); без него — первый слот/«Обед»."""
    if kind not in ('lunch', 'badge') or not isinstance(checked, bool):
        raise ValidationError('Некорректная отметка выдачи.')
    if kind == 'lunch':
        if checked:
            dc.issue_shift_meal(user, shift, operator, at, _resolve_slot(shift, slot_id))
        else:
            slot = dc.shift_meal_slots_qs().filter(shift=shift).first() if slot_id in (None, '') else _resolve_slot(shift, slot_id)
            if slot:
                dc.revoke_shift_meal(user, shift, operator, slot)
    elif not shift.event.event_group_id:
        raise ValidationError('У позиции не указано мероприятие для выдачи значка.')
    elif checked:
        dc.issue_event_badge(user, shift.event.event_group, operator, at)
    else:
        dc.revoke_event_badge(user, shift.event.event_group, operator)


def position_handouts(event):
    """Два запроса на всю позицию вместо запросов для каждой строки каждой смены.

    meals — множество (user_id, slot_id); badges — user_id."""
    meals = set(dc.shift_meals_qs().filter(shift__event=event).values_list('user_id', 'slot_id'))
    badges = set(dc.event_badges_qs().filter(event_group_id=event.event_group_id).values_list('user_id', flat=True)) if event.event_group_id else set()
    return meals, badges


def meal_cells(user_id, slots, meals):
    """Группа галочек строки: [{'slot': {...}, 'checked': bool}] для шаблона."""
    return [{'slot': slot, 'checked': (user_id, slot['id']) in meals} for slot in slots]


def has_default_meal(user, shift):
    """Бот-чек-ин: «поел» = выдан первый приём пищи смены."""
    slot = dc.shift_meal_slots_qs().filter(shift=shift).first()
    return bool(slot) and dc.shift_meals_qs().filter(user=user, slot=slot).exists()


@transaction.atomic
def set_meal_slots(operator, shift, titles):
    """REQ-EVT-004: привести список слотов смены к titles (порядок = порядок строк).

    Совпавшие по названию слоты сохраняются вместе с выдачами, новые создаются, лишние удаляются
    (с выдачами). Правят менеджер и тимлид позиции; штаб — нет."""
    if not can_process_applications(operator, shift.event_id):
        raise PermissionDenied('Приёмы пищи правит менеджер или тимлид позиции.')
    if shift.event.event_status == 'finished':
        raise PermissionDenied('Позиция завершена. Сначала откройте её для редактирования.')
    titles = [' '.join(str(t).split()) for t in titles]
    titles = [t for t in titles if t]
    if len(titles) > MAX_MEAL_SLOTS:
        raise ValidationError(f'Не больше {MAX_MEAL_SLOTS} приёмов пищи на смену.')
    if any(len(t) > 40 for t in titles):
        raise ValidationError('Название приёма пищи — не длиннее 40 символов.')
    if len({t.lower() for t in titles}) != len(titles):
        raise ValidationError('Названия приёмов пищи не должны повторяться.')
    existing = {slot.title.lower(): slot for slot in dc.shift_meal_slots_qs().filter(shift=shift)}
    keep = {t.lower() for t in titles}
    for key, slot in existing.items():
        if key not in keep:
            dc.delete_meal_slot(slot, operator)
    for position, title in enumerate(titles):
        slot = existing.get(title.lower())
        if slot:
            dc.save_meal_slot_position(slot, position)
        else:
            dc.create_meal_slot(shift, title, position, operator)


@transaction.atomic
def set_participation_handout(operator, participation_id, kind, checked, slot_id=None):
    part = dc.participations_qs().select_related('user', 'event_day__event__event_group').filter(pk=participation_id).first()
    if not part:
        raise Http404('Участие не найдено.')
    if not can_process_applications(operator, part.event_day.event_id):
        raise PermissionDenied('Нет доступа к выдаче на этой позиции.')
    if part.event_day.event.event_status == 'finished':
        raise PermissionDenied('Позиция завершена. Сначала откройте её для редактирования.')
    dc.users_qs().select_for_update().get(pk=part.user_id)
    change_handout(part.user, part.event_day, operator, kind, checked, timezone.now(), slot_id)
    return {'checked': checked, 'kind': kind, 'user_id': part.user_id,
            'shift_id': part.event_day_id, 'slot_id': slot_id or None, 'group_id': part.event_day.event.event_group_id}


def presence_stats(rows) -> dict:
    """Явка и обед смены по строкам таблицы набора (только принятые на смену).

    expected — принято; arrived/excused/absent/unmarked — по статусу участия;
    ate — поели среди пришедших (обед — чтобы никто не остался голодным и не поел дважды)."""
    stats = dict(expected=0, arrived=0, excused=0, absent=0, unmarked=0, ate=0)
    for row in rows:
        if row['decision'].status != 'approved':
            continue
        stats['expected'] += 1
        status = row['participation'].status if row['participation'] else 'pending'
        if status == 'attended':
            stats['arrived'] += 1
            stats['ate'] += 1 if row.get('meal') else 0
        elif status == 'absent_excused':
            stats['excused'] += 1
        elif status == 'absent_unexcused':
            stats['absent'] += 1
        else:
            stats['unmarked'] += 1
    return stats
