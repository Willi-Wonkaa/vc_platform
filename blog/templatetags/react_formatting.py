"""Форматирование дат и времени как в Django Templates."""

from django.template.defaultfilters import date as format_date
from django.template.defaultfilters import time as format_time
from django.utils.timezone import template_localtime


def date(value, format_string=None):
    return format_date(template_localtime(value), format_string)


def time(value, format_string=None):
    return format_time(template_localtime(value), format_string)
