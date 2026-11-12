"""Общие импорты для доменных модулей пакета blog.forms.

Доменные файлы начинают с `from ._common import *` — получают `forms`, утилиты
времени и все модели, чтобы не дублировать шапку. `__all__` включает и имена без
подчёркивания (модели/утилиты) — для `import *`.
"""
from datetime import datetime, time

from django import forms
from django.utils import timezone

from data_base import data_controller as dc
from blog.models import (
    Event, EventComment, EventShift, Participation, Application, UserComment, EventFeedback,
    Const, Season, Organization, Organizer, User, Location,
    EventCategory, PositionTemplate, EventPerk, ExternalExperience, EventRequirement, UserRequirementException,
    ThankYouLetterTemplate, LetterFont,
)

# Модели остаются в импорте только для `ModelForm.Meta.model`, аннотаций и схемы полей
# форм (типы виджетов/полей). Любой доступ к данным (queryset'ы полей, запись M2M-связей,
# валидационные проверки) — через `dc` (data_controller), см. coding-principles §1–2.
__all__ = [
    'datetime', 'time', 'forms', 'timezone', 'dc',
    'Event', 'EventComment', 'EventShift', 'Participation', 'Application', 'UserComment',
    'EventFeedback', 'Const', 'Season', 'Organization', 'Organizer', 'User',
    'Location', 'EventCategory', 'PositionTemplate', 'EventPerk', 'ExternalExperience', 'EventRequirement', 'UserRequirementException',
    'ThankYouLetterTemplate', 'LetterFont', 'RuPhoneField',
]


class RuPhoneField(forms.CharField):
    """Телефон: только мобильный РФ, хранится как +79001234567, показывается как
    +7 (900) 123-45-67; маска ввода — static/blog/js/forms.js (initPhoneMasks)."""
    def __init__(self, **kwargs):
        kwargs.setdefault('max_length', 20)
        kwargs.setdefault('widget', forms.TextInput(attrs={
            'data-phone-mask': '', 'inputmode': 'tel', 'autocomplete': 'tel',
            'placeholder': '+7 (900) 123-45-67'}))
        super().__init__(**kwargs)

    def prepare_value(self, value):
        from blog.services.phones import format_ru_phone
        return format_ru_phone(value) if value else value

    def to_python(self, value):
        value = super().to_python(value)
        if value in self.empty_values:
            return value
        from blog.services.phones import normalize_ru_phone
        return normalize_ru_phone(value)
