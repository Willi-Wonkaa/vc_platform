"""Единые форматтеры даты/времени для отчётов, экспортов и справок.

Сводит воедино 4+ почти одинаковых локальных копии (`_fmt_dt`, `_fmt_date`,
`_fmt_dt_local`, `_fmt_day`), что расходились по краевым случаям (audit-reuse.md §2).
Здесь ОДНА реализация каждого формата.

Не дубли (свою логику НЕ переносим сюда): `_days_ago` (вычисление, а не формат) и
`_fmt_day` в `custom_tags.py` (особый формат `dd.mm.yy (день недели)`).
"""

from django.utils import timezone

DASH = '—'


def _local(value):
    """Aware datetime переводится в часовой пояс проекта; date и старые naive не меняем."""
    return timezone.localtime(value) if hasattr(value, 'tzinfo') and timezone.is_aware(value) else value


def fmt_date(value) -> str:
    """Дата как `dd.mm.YYYY`. Пусто/None → «—». Не-дата → str(value).
    Заменяет `_fmt_date` (reports) и `_fmt_day` (pgas)."""
    if not value:
        return DASH
    try:
        return _local(value).strftime('%d.%m.%Y')
    except AttributeError:
        return str(value)


def fmt_dt(value, with_time: bool = True) -> str:
    """Дата-время как `dd.mm.YYYY HH:MM` (или только дата при `with_time=False`).
    Пусто/None → «—». Не-дата → str(value). Заменяет `_fmt_dt` (report_builders,
    report_exports) и `_fmt_dt_local` (reports).

    Если у значения нет времени (date без hour), время не дописываем даже при
    `with_time=True` — как делал авто-режим `report_exports._fmt_dt`."""
    if not value:
        return DASH
    if not hasattr(value, 'strftime'):
        return str(value)
    has_time = hasattr(value, 'hour')
    fmt = '%d.%m.%Y %H:%M' if (with_time and has_time) else '%d.%m.%Y'
    return _local(value).strftime(fmt)


def fmt_time(value) -> str:
    """Время `HH:MM` по Москве (TIME_ZONE): aware-datetime из БД хранится в UTC, и
    прямой strftime показал бы смену 07:15 как 04:15. Пусто/None → «—»."""
    if not value:
        return DASH
    return _local(value).strftime('%H:%M')


def fmt_num(value):
    """Дробное число платформы: до 2 знаков (половина — вверх), без хвостовых нулей,
    десятичная запятая: 12.00003 → «12», 12.50 → «12,5». Целые — как есть; не-числа
    (None, «—», строки, bool) возвращаются без изменений, чтобы работал `|default`."""
    from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return value
    if isinstance(value, int):
        return str(value)
    try:
        d = Decimal(repr(value) if isinstance(value, float) else value)
        d = d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        return str(value)
    text = format(d, 'f').rstrip('0').rstrip('.')
    if text in ('-0', ''):
        text = '0'
    return text.replace('.', ',')


def tg_username(value) -> str:
    """Ник Telegram без `@` и ссылки: '@ivan', 't.me/ivan', ' ivan ' → 'ivan' (REQ-UI-001)."""
    s = str(value or '').strip()
    for prefix in ('https://', 'http://', 'www.', 't.me/', 'telegram.me/'):
        if s.lower().startswith(prefix):
            s = s[len(prefix):]
    return s.strip().lstrip('@').strip()


def tg_handle(value) -> str:
    """Ник для показа: всегда с `@` ('@ivan'), пустая строка, если ника нет."""
    name = tg_username(value)
    return f'@{name}' if name else ''


_WEEKDAYS = ('пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс')


def fmt_day_short(value) -> str:
    """Короткий день с днём недели: «21.11 (пт)» — для выбора дней в пуле заявок и в боте."""
    if not value:
        return DASH
    return f'{value:%d.%m} ({_WEEKDAYS[value.weekday()]})'
