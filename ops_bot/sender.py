"""Фоновые циклы технического бота.

- события (`ops_events`): деплой, регистрации, входы, ошибки → подписчикам по темам;
  оповещения пользователям (тема notifications, REQ-ADM-005) — одной сводкой на группу;
- поток действий (`interaction_log`) → тем, у кого включена тема «activity», пачками;
- сторож основного бота: раз в минуту getMe (время ответа Telegram через наш прокси) и
  getWebhookInfo (pending_update_count: апдейты копятся — бот их не забирает).
"""
import asyncio
import json
import logging
import time

from aiogram.exceptions import TelegramAPIError
from asgiref.sync import sync_to_async
from django.conf import settings
from django.db import close_old_connections
from django.utils import timezone

from blog.services import ops_bot as svc
from blog.services import ops_events
from data_base import data_controller as dc

logger = logging.getLogger('vc.bot.ops')
MAX_MESSAGE = 3800
BACKLOG_LIMIT = 40  # после долгого простоя не заваливаем чат: старое помечаем пропущенным


def _db(fn):
    def run(*args, **kwargs):
        close_old_connections()
        return fn(*args, **kwargs)
    return sync_to_async(run)


def _subscribers(topic):
    return [s for s in dc.ops_subscribers_qs().filter(telegram_id__isnull=False) if s.wants(topic)]


def _event_text(event):
    text = svc.h(event.text)
    payload = event.payload or {}
    if event.kind == 'error' and payload:
        details = json.dumps(payload, ensure_ascii=False, indent=1, default=str)
        text += f'\n<pre>{svc.h(details[:2500])}</pre>'
    when = timezone.localtime(event.created_at).strftime('%d.%m %H:%M:%S')
    return f'<code>{when}</code> {text}'[:4000]


NOTIFY_TOPIC = 'notifications'


def _take_events(now=None):
    """→ ([(ids, тема, текст)], пропущено). Оповещения пользователям не попадают под сброс
    бэклога: их много, и они сводятся в одно сообщение на группу (окно — ops_events)."""
    events = dc.pending_ops_events(limit=500, exclude_kind=NOTIFY_TOPIC)
    skipped = 0
    if len(events) > BACKLOG_LIMIT:
        skipped = len(events) - BACKLOG_LIMIT
        dc.mark_ops_events_sent([e.pk for e in events[:skipped]])
        events = events[skipped:]
    result = [([e.pk], e.kind, _event_text(e)) for e in events]
    notes = dc.pending_ops_events(limit=5000, kind=NOTIFY_TOPIC)
    for ids, text in svc.notification_groups(notes, now or timezone.now(), ops_events.NOTIFY_WINDOW_SECONDS):
        result.append((ids, NOTIFY_TOPIC, text))
    return result, skipped


async def _deliver(bot, events):
    for ids, kind, text in events:
        for s in await _db(_subscribers)(kind):
            await _send(bot, s.telegram_id, text)
        await _db(dc.mark_ops_events_sent)(ids)


async def _send(bot, chat_id, text):
    try:
        await bot.send_message(chat_id, text, disable_web_page_preview=True)
    except TelegramAPIError as error:
        logger.warning('ops: не отправлено %s: %s', chat_id, error)


async def events_loop(bot):
    while True:
        try:
            events, skipped = await _db(_take_events)()
            if skipped:
                for s in await _db(_subscribers)('error'):
                    await _send(bot, s.telegram_id, f'⚠️ Пропущено {skipped} старых событий (бот долго не работал).')
            await _deliver(bot, events)
        except Exception:
            logger.exception('ops: сбой рассылки событий')
        await asyncio.sleep(2)


def _chunks(lines):
    chunk = ''
    for line in lines:
        if len(chunk) + len(line) + 1 > MAX_MESSAGE:
            yield chunk
            chunk = ''
        chunk += line + '\n'
    if chunk:
        yield chunk


async def activity_loop(bot):
    cursor = await _db(dc.last_interaction_id)()
    while True:
        try:
            items = await _db(dc.interactions_after)(cursor, 300)
            if items:
                cursor = items[-1].pk
                subscribers = await _db(_subscribers)('activity')
                if subscribers:
                    lines = await _db(svc.activity_lines)(items)
                    for chunk in _chunks(lines):
                        for s in subscribers:
                            await _send(bot, s.telegram_id, chunk)
        except Exception:
            logger.exception('ops: сбой потока действий')
        await asyncio.sleep(3)


async def watchdog_loop(health):
    """Сторож основного бота. Тревога — при смене состояния (и одна — при восстановлении)."""
    if not settings.TG_BOT_TOKEN:
        health['bot'] = 'токен основного бота не задан'
        return
    from tg_bot.bot import create_bot
    main = create_bot()
    problem, pending_seen = None, 0
    while True:
        started = time.monotonic()
        try:
            await main.get_me()
            latency = time.monotonic() - started
            info = await main.get_webhook_info()
            pending = info.pending_update_count or 0
            pending_seen = pending_seen + 1 if pending else 0
            if pending_seen >= 2:
                state = f'не забирает апдейты: в очереди {pending} уже больше минуты'
            elif latency > 3:
                state = f'Telegram отвечает медленно: getMe {latency:.1f} с'
            else:
                state = None
            health['bot'] = state or f'в норме (getMe {latency:.2f} с, в очереди {pending})'
        except Exception as error:  # сеть / прокси / токен
            state = f'нет связи с Telegram: {type(error).__name__}: {error}'[:300]
            health['bot'] = state
        health['checked_at'] = timezone.localtime().strftime('%d.%m %H:%M:%S')
        if state != problem:
            if state:
                ops_events.emit('error', f'🚨 Основной бот: {state}', {'type': 'bot_watchdog'})
            elif problem:
                ops_events.emit('error', '✅ Основной бот снова в норме', {'type': 'bot_watchdog'})
            problem = state
        await asyncio.sleep(60)


async def daily_backup_loop(bot):
    """В конце дня (23:55 МСК) — бэкап базы файлом всем, у кого включена тема «backup».
    Признак «сегодня уже сделан» — файл в BACKUP_DIR/daily, поэтому рестарт не дублирует."""
    from aiogram.types import FSInputFile
    from blog.services import backup
    while True:
        try:
            if await _db(backup.daily_due)():
                path = await _db(backup.make_backup)('daily')
                for s in await _db(_subscribers)('backup'):
                    try:
                        await bot.send_document(s.telegram_id, FSInputFile(path), caption=backup.describe(path))
                    except TelegramAPIError as error:
                        logger.warning('ops: бэкап не отправлен %s: %s', s.telegram_id, error)
        except Exception as error:
            logger.exception('ops: сбой ежедневного бэкапа')
            ops_events.emit('error', f'❌ Ежедневный бэкап не удался: {error}', {'type': 'backup'})
            await asyncio.sleep(600)
        await asyncio.sleep(60)
