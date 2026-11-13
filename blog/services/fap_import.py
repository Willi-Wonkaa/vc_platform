"""Импорт ФиП в мероприятие по функциям (решение пользователя 2026-11-13).

Используется везде, где обрабатывается ФиП: загрузка файла/Google на странице
мероприятия (`event_sheets.apply_prepared_sheet`) и миграция старой базы
(`legacy_migration.apply_fap`). Вход — `fap_functions.function_plan(...)`.

- функция мероприятия = одна запись `Event` (название = функция пула) со связью с
  функцией пула и записью в списке функций мероприятия (`EventDirection`);
- на каждый день — одна смена (`save_function_shift`): check-in…check-out, «нужно» —
  сумма, план ролей пустой (по умолчанию «1 тим-лидер + волонтёры»);
- повторный импорт не дублирует: функция ищется по названию, смена — по дню;
- тим-лидеры: человек ищется по ФИО (однозначно) → роль ТЛ + назначение на функцию;
  с пометкой дня — на чужие дни ставится резерв (синхронизация его туда не вернёт);
  не найден / несколько — в отчёт `leaders_missing` (назначить вручную).
Уведомлений не шлём: импорт часто идёт по прошлым мероприятиям (миграция).
"""
from datetime import datetime
import re

from django.db import transaction

from data_base import data_controller as dc
from blog.services.position_pool import (
    _key, apply_default_categories, function_category, position_function,
)


# Как пишут имена тим-лидеров в ФиП (2026-11-13): «Даша Сазонова», «Вова Голубинский».
DIMINUTIVES = {
    'даша': ('Дарья',), 'дима': ('Дмитрий',), 'вова': ('Владимир',), 'володя': ('Владимир',),
    'соня': ('Софья', 'София'), 'саша': ('Александр', 'Александра'), 'вика': ('Виктория',),
    'стас': ('Станислав',), 'катя': ('Екатерина',), 'настя': ('Анастасия',), 'маша': ('Мария',),
    'ваня': ('Иван',), 'женя': ('Евгений', 'Евгения'), 'леша': ('Алексей',), 'лёша': ('Алексей',),
    'миша': ('Михаил',), 'коля': ('Николай',), 'юля': ('Юлия',), 'таня': ('Татьяна',),
    'наташа': ('Наталья', 'Наталия'), 'оля': ('Ольга',), 'лена': ('Елена',), 'ира': ('Ирина',),
    'аня': ('Анна',), 'поля': ('Полина',), 'гриша': ('Григорий',), 'никита': ('Никита',),
    'ксюша': ('Ксения',), 'лиза': ('Елизавета',), 'надя': ('Надежда',), 'света': ('Светлана',),
}


def _first_name_variants(first):
    key = first.casefold()
    variants = [first, *DIMINUTIVES.get(key, ())]
    if key.endswith('ия'):
        variants.append(first[:-2] + 'ья')  # Наталия → Наталья
    elif key.endswith('ья'):
        variants.append(first[:-2] + 'ия')
    return list(dict.fromkeys(variants))


def _find_leader(name):
    """Человек по имени из ФиП — только однозначно: ФИО (имя в любом порядке, уменьшительное,
    «-ия/-ья»), а «Андрей @ник» — по Telegram-нику."""
    username = re.search(r'@([\w.]+)', name)
    if username:
        found = dc.users_by_telegram_username(username.group(1))
        return found[0] if len(found) == 1 else None
    parts = name.split()
    if len(parts) < 2:
        return None
    found = {}
    for first, last in ((parts[0], ' '.join(parts[1:])), (parts[-1], ' '.join(parts[:-1]))):
        for variant in _first_name_variants(first):
            for user in dc.users_by_full_name(variant, last):
                found[user.pk] = user
        if found:
            break
    return next(iter(found.values())) if len(found) == 1 else None


def _function_event(operator, group, name, existing):
    event = existing.get(_key(name))
    if event is None:
        event = dc.create_group_function_event(group, name, operator)
        existing[_key(name)] = event
    category = function_category(name, operator)
    if category is not None and position_function(event) is None:
        dc.set_event_function(event, category)
        apply_default_categories(event, category)
    from blog.services import event_functions
    if category is not None:
        event_functions.add_function(operator, group, category=category)
    return event


def function_events(group) -> dict:
    """{ключ названия функции: Event} — функции мероприятия."""
    existing = {}
    for event in dc.events_qs().filter(event_group=group):
        fn = position_function(event)
        existing.setdefault(_key(fn.name if fn else event.title), event)
    return existing


def ensure_function_event(operator, group, name):
    """Функция мероприятия по названию (из пула или новая) — создаёт, если её нет."""
    return _function_event(operator, group, name, function_events(group))


@transaction.atomic
def apply_functions(operator, group, plan) -> dict:
    """Создать/обновить функции, смены и тим-лидеров мероприятия по плану ФиП."""
    from blog.services.shift_roles import sync_team_leads
    existing = function_events(group)
    report = {'functions': [], 'leaders_missing': [], 'leaders_found': []}
    for fn in plan['functions']:
        if not fn['days']:
            continue
        event = _function_event(operator, group, fn['name'], existing)
        shifts = {}
        for day, item in fn['days'].items():
            shifts[day] = dc.save_function_shift(event, day, datetime.fromisoformat(item['start']),
                                                 datetime.fromisoformat(item['end']), item['needed'], operator)
        per_day = {}
        for leader in fn['leaders']:
            user = _find_leader(leader['name'])
            if user is None:
                if leader['name'] not in report['leaders_missing']:
                    report['leaders_missing'].append(leader['name'])
                continue
            report['leaders_found'].append(leader['name'])
            if not dc.has_active_team_leader_role(user):
                dc.create_team_leader_role(user, assigned_by=operator)
            dc.add_event_staff(event, user, 'team_lead')
            if leader['days']:
                per_day[user.pk] = (user, set(leader['days']))
        sync_team_leads(event, operator)
        # Тим-лидер «по дням»: на чужой день — резерв (sync_team_leads его туда не вернёт).
        for user, days in per_day.values():
            for day, shift in shifts.items():
                if day in days:
                    continue
                decision = dc.application_shift_decisions_qs().filter(shift=shift, application__user=user).first()
                if decision is not None and decision.status != 'rejected':
                    dc.set_shift_decision(decision.application, shift, 'rejected', assigned_by=operator)
                    dc.set_decision_role(decision, '', operator)
                    dc.delete_participations(user, shift)
        report['functions'].append({'event': event, 'name': fn['name'], 'days': fn['days']})
    return report
