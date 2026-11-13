"""Middleware диспетчера aiogram — единая точка перехвата апдейтов для аналитики
(см. tg_bot/bot.py create_dispatcher). Пишет BotSessionPing (онлайн-график) на каждый
апдейт и ButtonClickEvent(source='bot') на callback-кнопки и команды.
"""
import time

from aiogram import BaseMiddleware
from asgiref.sync import sync_to_async
from django.db import close_old_connections

from blog.logging_utils import get_bot_logger
from data_base import data_controller as dc

logger = get_bot_logger(__name__)


def _record_activity(telegram_id, action_key):
    close_old_connections()
    from blog.services import roles as roles_service

    user = dc.get_user_by_telegram_id(telegram_id)
    dc.create_bot_session_ping(user)
    if action_key:
        dc.create_button_click(
            source='bot',
            user=user,
            web_session=None,
            role_snapshot=roles_service.role_slug(user) if user else 'volunteer',
            action_key=action_key[:150],
            label='',
        )


def _normalize_action_key(event):
    """Сводит callback_data/текст сообщения к стабильному ключу для группировки на
    дашборде: параметризованные callback_data (`apply:123`, `rate:5:9`) теряют
    динамический хвост (id/значение), reply-кнопки/команды учитываются как есть.
    Список известных ключей для дашборда — `blog.services.analytics.BOT_ACTION_REGISTRY`,
    держать в синхроне при добавлении новых кнопок в `tg_bot/keyboards.py`."""
    callback_data = getattr(event, 'data', None)
    if callback_data:
        prefix = callback_data.split(':', 1)[0]
        return f'cb:{prefix}'
    text = getattr(event, 'text', None)
    if not text:
        return None
    if text.startswith('/'):
        return f'cmd:{text.split()[0]}'
    return f'menu:{text}'


def _button_label(event):
    """Подпись inline-кнопки, которую нажали (по callback_data в клавиатуре сообщения)."""
    markup = getattr(getattr(event, 'message', None), 'reply_markup', None)
    for row in getattr(markup, 'inline_keyboard', None) or []:
        for button in row:
            if getattr(button, 'callback_data', None) == event.data:
                return button.text
    return ''


def _record_interaction(event, duration_ms):
    """Технический бот: действие в журнал (что написал / какую кнопку нажал, за сколько ответили)."""
    close_old_connections()
    from blog.services import ops_events
    sender = event.from_user
    callback = getattr(event, 'data', None)
    if callback is not None:
        kind, text, button = 'callback', callback, _button_label(event)
    else:
        kind, button = 'message', ''
        text = getattr(event, 'text', None) or getattr(event, 'caption', None) or ''
        if not text:
            content = getattr(event, 'content_type', '') or 'сообщение'
            text = f'[{content}]'
    chat = getattr(getattr(event, 'message', None), 'chat', None) or getattr(event, 'chat', None)
    ops_events.track_bot_update(
        user=dc.get_user_by_telegram_id(sender.id), telegram_id=sender.id, username=sender.username or '',
        kind=kind, text=text[:450], button=button, duration_ms=duration_ms, chat_id=getattr(chat, 'id', None),
        tg_name=' '.join(filter(None, [getattr(sender, 'first_name', ''), getattr(sender, 'last_name', '')])))


class ActivityMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        telegram_id = None
        try:
            telegram_id = event.from_user.id if event.from_user else None
            action_key = _normalize_action_key(event)
            if telegram_id is not None:
                await sync_to_async(_record_activity)(telegram_id, action_key)
        except Exception:
            logger.exception('Сбой ActivityMiddleware (аналитика бота)')
        started = time.monotonic()
        try:
            return await handler(event, data)
        finally:
            if telegram_id is not None:
                try:
                    await sync_to_async(_record_interaction)(event, int((time.monotonic() - started) * 1000))
                except Exception:
                    logger.exception('Сбой журнала действий бота')
