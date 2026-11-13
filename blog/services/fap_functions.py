"""ФиП → функции мероприятия (решение пользователя 2026-11-13).

Функция = блок колонки B ФиП (блоки с одной функцией сливаются), а не каждая строка
«Позиция». На каждый день у функции одна смена: от самого раннего check-in до самого
позднего check-out её строк (время, к которому приходят волонтёры), «нужно людей» —
сумма строк дня, позиции — только числом (строк с людьми в этот день). План ролей не
заполняется: роли видно, провалившись в мероприятие.

Тим-лидеры — из колонки C: ячейка делится на людей («и», запятые, точка с запятой,
переносы); «(суббота)», «(вс)», «(15.11)» — день человека; объединённая на несколько
функций ячейка относится ко всем этим функциям.

Вход — результат `fap_workbook.read_xlsx`; выход — чистые данные без БД:
    {'dates': [...], 'warnings': [...], 'functions': [
        {'name', 'code', 'rows': [названия строк],
         'leaders': [{'name', 'days': [даты] | None}],
         'days': {дата: {'start', 'end', 'needed', 'positions'}}}]}
"""
from collections import OrderedDict
from datetime import date
import re

WEEKDAYS = (
    ('понедельник', 'пн'), ('вторник', 'вт'), ('среда', 'среду', 'ср'), ('четверг', 'чт'),
    ('пятница', 'пятницу', 'пт'), ('суббота', 'субботу', 'сб'), ('воскресенье', 'вс'),
)


def _days_for(spec: str, dates) -> list:
    """Даты из пометки «(суббота)» / «(сб, вс)» / «(15.11)»; не распознано — []."""
    spec = spec.casefold().replace('ё', 'е')
    found = set()
    for day, month in re.findall(r'(\d{1,2})\.(\d{1,2})', spec):
        found |= {d for d in dates if (int(d[8:10]), int(d[5:7])) == (int(day), int(month))}
    words = set(re.findall(r'[а-я]+', spec))
    for weekday, names in enumerate(WEEKDAYS):
        if words & set(names):
            found |= {d for d in dates if date.fromisoformat(d).weekday() == weekday}
    return sorted(found)


def split_leaders(raw_names, dates) -> list:
    """[{'name', 'days'}] из строк колонки тим-лидеров; days=None — все дни."""
    result = OrderedDict()
    for raw in raw_names:
        for token in re.split(r'\s*[,;\n]\s*|\s+и\s+', raw or ''):
            token = token.strip()
            if not token:
                continue
            specs = re.findall(r'\(([^)]*)\)', token)
            name = re.sub(r'\s*\([^)]*\)\s*', ' ', token).strip(' -—')
            name = re.sub(r'\s+', ' ', name)
            if not name:
                continue
            days = sorted({d for spec in specs for d in _days_for(spec, dates)}) or None
            if name in result and result[name] is not None:
                result[name] = None if days is None else sorted(set(result[name]) | set(days))
            elif name not in result:
                result[name] = days
    return [{'name': name, 'days': days} for name, days in result.items()]


def function_plan(plan) -> dict:
    dates = plan['dates']
    functions = OrderedDict()
    for direction in plan['directions']:
        fn = functions.setdefault(direction['name'], {
            'name': direction['name'], 'code': direction.get('code', ''), 'rows': [], 'leaders_raw': [],
            'days': OrderedDict(),
        })
        fn['leaders_raw'] += [n for n in direction.get('leaders_raw', []) if n not in fn['leaders_raw']]
        for position in direction['positions']:
            fn['rows'].append(position['name'])
            for day in position['days']:
                for shift in day['shifts']:
                    if not shift.get('count'):
                        continue
                    item = fn['days'].setdefault(day['date'], {'start': shift['start'], 'end': shift['end'],
                                                                'needed': 0, 'positions': 0})
                    item['start'] = min(item['start'], shift['start'])
                    item['end'] = max(item['end'], shift['end'])
                    item['needed'] += shift['count']
                    item['positions'] += 1
    result = []
    for fn in functions.values():
        fn['leaders'] = split_leaders(fn.pop('leaders_raw'), dates)
        fn['days'] = OrderedDict(sorted(fn['days'].items()))
        result.append(fn)
    return {'dates': dates, 'warnings': list(plan.get('warnings', [])), 'functions': result}
