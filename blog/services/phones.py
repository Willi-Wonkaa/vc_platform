"""Телефон волонтёра: только российские мобильные (SIM) номера.

Хранение — `+79001234567`, показ — `+7 (900) 123-45-67`. Принимаем привычные варианты
ввода: `+7…`, `8…`, `7…` и 10 цифр без кода страны; пробелы, скобки, дефисы не важны.
Мобильный номер РФ — код страны 7 и 10 цифр, начинающихся с 9.
"""
import re

from django.core.exceptions import ValidationError

ERROR = 'Укажите российский мобильный номер, например +7 (900) 123-45-67.'


def _digits(raw):
    digits = re.sub(r'\D', '', str(raw or ''))
    if len(digits) == 11 and digits[0] in '78':
        digits = digits[1:]
    return digits


def normalize_ru_phone(raw) -> str:
    """`+79001234567` или ValidationError, если это не мобильный номер РФ."""
    text = str(raw or '').strip()
    if re.search(r'[^\d\s()+\-.]', text):
        raise ValidationError(ERROR)
    digits = _digits(text)
    if text.startswith('+') and not text.startswith('+7'):
        raise ValidationError(ERROR)
    if len(digits) != 10 or digits[0] != '9':
        raise ValidationError(ERROR)
    return '+7' + digits


def format_ru_phone(value) -> str:
    """`+7 (900) 123-45-67`; нераспознанное значение возвращается как есть."""
    try:
        digits = normalize_ru_phone(value)[2:]
    except ValidationError:
        return str(value or '')
    return f'+7 ({digits[:3]}) {digits[3:6]}-{digits[6:8]}-{digits[8:]}'
