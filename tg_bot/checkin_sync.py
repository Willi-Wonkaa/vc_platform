"""Telegram-сторона отметки через бота: доставка запросов, правка их копий у всех
подтверждающих, перекличка (перенос отмеченной строки вниз, шапка и разделитель).

Источник истины — БД (blog/services/bot_checkin.py); здесь только приведение чата к ней.
Зовётся из хендлеров сразу после действия и из цикла уведомлений (tg_bot/notifier.py)
каждые несколько секунд — так подхватываются отметки с сайта, QR и из запросов.
"""
import asyncio

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from asgiref.sync import sync_to_async

from blog.logging_utils import get_bot_logger
from tg_bot import keyboards as kb
from tg_bot.services import checkin as svc

logger = get_bot_logger(__name__)
_request_lock = asyncio.Lock()
_roll_locks: dict = {}


def _roll_lock(roll_call_id):
    return _roll_locks.setdefault(roll_call_id, asyncio.Lock())


def _star_markup(entry_id, status, starred):
    return kb.roll_call_star(entry_id, starred) if status == 'attended' else None


async def deliver_request(bot: Bot, result: dict):
    """Разослать карточку запроса подтверждающим и запомнить их сообщения."""
    for chat_id, text, can_mute in result['deliveries']:
        try:
            sent = await bot.send_message(chat_id, text, reply_markup=kb.checkin_decision(result['request_id'], can_mute))
        except TelegramAPIError as e:
            logger.warning('Запрос отметки %s не доставлен в %s: %s', result['request_id'], chat_id, e)
            continue
        await sync_to_async(svc.save_delivery)(result['request_id'], chat_id, sent.message_id)


async def sync_requests(bot: Bot):
    """Переписать карточки решённых/закрытых запросов у всех получателей, уведомить волонтёра."""
    async with _request_lock:
        for item in await sync_to_async(svc.request_sync_plan)():
            for chat_id, message_id, text in item['edits']:
                try:
                    await bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=None)
                except TelegramAPIError as e:
                    logger.debug('Карточку запроса %s/%s не обновить: %s', chat_id, message_id, e)
            if item['notify']:
                try:
                    await bot.send_message(*item['notify'])
                except TelegramAPIError as e:
                    logger.warning('Волонтёру не отправлен итог отметки: %s', e)
            await sync_to_async(svc.mark_request_synced)(item['request_id'])


async def send_roll_call(bot: Bot, roll_call_id: int):
    """Первичная отправка: шапка, неотмеченные с кнопками, затем отмеченные под разделителем."""
    async with _roll_lock(roll_call_id):
        snap = await sync_to_async(svc.roll_call_snapshot)(roll_call_id)
        chat = snap['chat_id']
        header = await bot.send_message(chat, snap['header'])
        entries, separator_id = [], None
        for entry_id, text in snap['pending']:
            sent = await bot.send_message(chat, text, reply_markup=kb.roll_call_entry(entry_id))
            entries.append((entry_id, sent.message_id, 'pending'))
        if snap['marked']:
            separator_id = (await bot.send_message(chat, snap['separator'])).message_id
            for entry_id, text, status, starred in snap['marked']:
                sent = await bot.send_message(chat, text, reply_markup=_star_markup(entry_id, status, starred))
                entries.append((entry_id, sent.message_id, status))
        await sync_to_async(svc.save_roll_messages)(roll_call_id, header.message_id, separator_id, entries)


async def sync_roll_call(bot: Bot, roll_call_id: int):
    """Строка с изменившимся статусом удаляется и появляется заново внизу: отмеченные
    уходят под разделитель, а сверху остаются те, кого ещё ищут."""
    async with _roll_lock(roll_call_id):
        plan = await sync_to_async(svc.roll_call_plan)(roll_call_id)
        if not plan:
            return
        chat, separator_id, entries = plan['chat_id'], plan['separator_id'], []
        for change in plan['changes']:
            if change['message_id']:
                try:
                    await bot.delete_message(chat, change['message_id'])
                except TelegramAPIError as e:
                    logger.debug('Строку переклички %s не удалить: %s', change['message_id'], e)
            if change['status'] == 'pending':
                sent = await bot.send_message(chat, change['text'], reply_markup=kb.roll_call_entry(change['entry_id']))
            else:
                if not separator_id:
                    separator_id = (await bot.send_message(chat, plan['separator'])).message_id
                sent = await bot.send_message(chat, change['text'], reply_markup=_star_markup(
                    change['entry_id'], change['status'], change['starred']))
            entries.append((change['entry_id'], sent.message_id, change['status']))
        await sync_to_async(svc.save_roll_messages)(roll_call_id, None, separator_id, entries)
        for message_id, text in ((plan['header_id'], plan['header']), (separator_id, plan['separator'])):
            if not message_id:
                continue
            try:
                await bot.edit_message_text(text, chat_id=chat, message_id=message_id)
            except TelegramAPIError as e:
                logger.debug('Шапку переклички не обновить: %s', e)


async def sync_all(bot: Bot):
    """Шаг цикла уведомлений: запросы + открытые переклички сегодняшних смен."""
    await sync_requests(bot)
    for roll_call_id in await sync_to_async(svc.active_roll_call_ids)():
        await sync_roll_call(bot, roll_call_id)
