"""Загрузчик текстовых шаблонов сообщений бота (tg-bot.md §11).

Все тексты, которые бот отправляет людям (ответы хендлеров и уведомления, которые
сайт ставит в очередь `bot_outbox`), лежат в `tg_bot/templates_text/<раздел>/*.txt` —
по одному файлу на сообщение или фрагмент сообщения (строку списка). Разметка — HTML
Telegram (`<b>`, `<i>`, `<code>`, `<a href>`), бот запущен в `ParseMode.HTML`;
кастомные эмодзи — шорткодом `:pin:` (пул и правила — `tg_bot/emoji.py`).

Использование:
    from tg_bot.templates_loader import render
    await message.answer(render('common/start_returning', name=user.first_name, role=role))

Шорткоды разворачиваются в самом шаблоне ДО подстановки значений: текст из БД
(название меро и т.п.) не превращается в эмодзи. Плейсхолдеры — `str.format`,
литеральные фигурные скобки — `{{` и `}}`. Содержимое кэшируется в памяти процесса.
"""
import string
from functools import lru_cache
from pathlib import Path

from django.conf import settings

from tg_bot.emoji import expand

TEMPLATES_DIR = Path(__file__).resolve().parent / 'templates_text'


@lru_cache(maxsize=None)
def _raw(template: str) -> str:
    path = TEMPLATES_DIR / f'{template}.txt'
    if not path.exists():
        raise FileNotFoundError(f'Шаблон сообщения не найден: {path}')
    # UTF-8; хвостовой перевод строки убираем, чтобы снизу не было пустой строки.
    return path.read_text(encoding='utf-8').rstrip('\n')


@lru_cache(maxsize=None)
def _load(template: str, custom_emoji: bool) -> str:
    return expand(_raw(template), custom_emoji)


def template_fields(template: str) -> set:
    """Имена плейсхолдеров шаблона (для тестов-страховки вызовов render)."""
    return {field for _, field, _, _ in string.Formatter().parse(_raw(template)) if field}


def render(template: str, **context) -> str:
    """Готовый текст шаблона `<template>.txt` с эмодзи и подставленными `{placeholders}`.

    Первый аргумент назван `template` (а не `name`), чтобы не конфликтовать с частым
    плейсхолдером `{name}`. Без плейсхолдеров — просто `render('common/no_access')`.
    """
    text = _load(template, bool(getattr(settings, 'TG_CUSTOM_EMOJI', True)))
    return text.format(**context) if context else text
