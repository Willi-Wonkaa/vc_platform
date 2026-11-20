"""Диспетчер исходящих уведомлений (tg-bot.md §7): забирает `bot_outbox`,
отправляет с ретраями; отдельно — проактивные запросы на оценку меро (§4.6),
которым нужна inline-клавиатура, поэтому они не идут через `bot_outbox`.
"""
import asyncio

from asgiref.sync import sync_to_async

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramForbiddenError

from tg_bot import services, keyboards as kb
from tg_bot.templates_loader import render
from blog.logging_utils import get_bot_logger, actor

logger = get_bot_logger(__name__)

POLL_INTERVAL_SECONDS = 5


def _report_sync(chat_id, text, kind, ok=True, error=''):
    from blog.services import ops_events
    ops_events.user_notification(chat_id, text, kind, ok=ok, error=error)


async def _report(chat_id, text, kind, ok=True, error=''):
    """Отправка оповещения → техбот (REQ-ADM-005). Сбой телеметрии отправку не задевает."""
    try:
        await sync_to_async(_report_sync)(chat_id, text, kind, ok, error)
    except Exception:
        logger.exception('Не удалось записать событие отправки для техбота.')


def _outbox_kind(item):
    from blog.services.notification_queue import outbox_kind
    return outbox_kind(item)
FEEDBACK_DELAY_HOURS = services.FEEDBACK_DELAY_HOURS
REMINDERS_INTERVAL_SECONDS = 60
JOURNEY_INTERVAL_SECONDS = 600  # REQ-STAT-002: граф путей — раз в 10 минут


async def _process_outbox_batch(bot: Bot):
    """Наступившие записи `bot_outbox` (срок `send_after` прошёл или не задан)."""
    items = await sync_to_async(services.fetch_pending_outbox)()
    for item in items:
        try:
            # Если у сообщения задано apply_event — прикрепляем inline-кнопку «Подать
            # заявку» на это меро (рассылка о новом мероприятии, tg-bot.md §4.4).
            # item.apply_event_id — FK-id, доступен без обращения к БД в async-контексте.
            reply_markup = kb.apply_button(item.apply_event_id) if item.apply_event_id else None
            # Запрос оценки, отправленный техадмином «сейчас» (REQ-ADM-004) — кнопки 1–10;
            # как и в обычном запросе, по таймеру их не снимаем.
            if item.rating_event_id:
                reply_markup = kb.rating_keyboard(item.rating_event_id)
            sent = await bot.send_message(
                chat_id=item.chat_id, text=item.text, reply_markup=reply_markup
            )
            await sync_to_async(services.mark_outbox_sent)(item.id)
            if item.apply_event_id and not item.rating_event_id:
                await sync_to_async(services.schedule_button_removal)(sent.chat.id, sent.message_id)
            logger.info('Outbox #%s доставлен chat=%s', item.id, item.chat_id)
        except TelegramAPIError as e:
            logger.warning('Не удалось отправить outbox #%s: %s', item.id, e)
            # Бот заблокирован — повторять бессмысленно, сразу «ошибка».
            final = await sync_to_async(services.mark_outbox_failed)(
                item.id, str(e), final=isinstance(e, TelegramForbiddenError))
            if final:
                await _report(item.chat_id, item.text, _outbox_kind(item), ok=False, error=str(e))
            continue
        await _report(item.chat_id, item.text, _outbox_kind(item))


async def _process_feedback_requests(bot: Bot):
    """Запрос оценки — один на мероприятие. Кнопки 1–10 НЕ снимаются по таймеру
    (2026-11-13): человек часто видит сообщение только на следующее утро."""
    participations = await sync_to_async(services.due_feedback_requests)(FEEDBACK_DELAY_HOURS)
    for p in participations:
        user = p.user
        if not user.telegram_id or not user.telegram_id.lstrip('-').isdigit():
            await sync_to_async(services.mark_feedback_requested)(p.id)
            continue
        event = p.event_day.event
        text = render('notify/feedback_request', title=event.title)
        try:
            await bot.send_message(
                chat_id=user.telegram_id,
                text=text,
                reply_markup=kb.rating_keyboard(event.id),
            )
            logger.info('Запрос оценки отправлен: participation=%s %s event=%s', p.id, actor(user), event.id)
            await _report(user.telegram_id, text, 'feedback_request')
        except TelegramAPIError as e:
            logger.warning(
                'Не удалось отправить запрос оценки: participation=%s %s: %s', p.id, actor(user), e
            )
            await _report(user.telegram_id, text, 'feedback_request', ok=False, error=str(e))
        await sync_to_async(services.mark_feedback_requested)(p.id)


async def _process_button_removals(bot: Bot):
    """Снимает inline-клавиатуру у сообщений, чей срок жизни (5 мин, tg-bot.md §0.2)
    истёк — `PendingButtonRemoval` наполняется хендлерами при отправке сообщений
    с кнопками через `services.schedule_button_removal`."""
    items = await sync_to_async(services.fetch_due_button_removals)()
    for item in items:
        try:
            await bot.edit_message_reply_markup(
                chat_id=item.chat_id, message_id=item.message_id, reply_markup=None,
            )
        except TelegramAPIError as e:
            # Сообщение могло быть уже отредактировано хендлером (кнопка нажата) или
            # удалено пользователем — это не ошибка диспетчера, просто нечего снимать.
            logger.debug('Не удалось снять клавиатуру у %s/%s: %s', item.chat_id, item.message_id, e)
        await sync_to_async(services.delete_button_removal)(item.id)


async def _process_shift_reminders():
    """Напоминания о сменах (накануне, за 3 ч, за 30 мин с QR) — ставятся в bot_outbox
    и уходят обычной доставкой; правила — blog/services/shift_reminders.py."""
    from blog.services.shift_reminders import enqueue_due_shift_reminders
    count = await sync_to_async(enqueue_due_shift_reminders)()
    if count:
        logger.info('Напоминаний о сменах поставлено в очередь: %s', count)
    # Дни рождения: поздравление в 10:00 и подсказка тим-лидерам перед сменой.
    from blog.services.birthdays import enqueue_due_birthdays
    await sync_to_async(enqueue_due_birthdays)()
    # Сезон = календарный год: 1 января прошлый закрывается, открывается новый.
    from blog.services.stats import ensure_calendar_season
    await sync_to_async(ensure_calendar_season)()
    # Там же раз в минуту — окончательное удаление мероприятий, пролежавших в архиве сутки.
    from blog.services.event_archive import purge_expired
    purged = await sync_to_async(purge_expired)()
    if purged:
        logger.info('Удалено из архива мероприятий (истёк срок): %s', purged)
    # Удалённые аккаунты (отдельная БД archive) — окончательно через 30 дней.
    from blog.services.account_archive import purge_expired as purge_accounts
    accounts = await sync_to_async(purge_accounts)()
    if accounts:
        logger.info('Удалено из архива аккаунтов (истёк срок): %s', accounts)


async def _update_journey_graph():
    """Пересчёт графа путей; сбой — только в лог, цикл уведомлений не страдает."""
    try:
        from blog.services.journey_graph import update_new_logs
        await sync_to_async(update_new_logs)()
    except Exception:
        logger.exception('Граф путей: сбой пересчёта.')


async def run_notifier_loop(bot: Bot):
    logger.info('Диспетчер уведомлений запущен.')
    loop = asyncio.get_running_loop()
    next_reminders_at = 0.0
    next_journey_at = 0.0
    while True:
        try:
            if loop.time() >= next_journey_at:
                next_journey_at = loop.time() + JOURNEY_INTERVAL_SECONDS
                await _update_journey_graph()
            if loop.time() >= next_reminders_at:
                next_reminders_at = loop.time() + REMINDERS_INTERVAL_SECONDS
                await _process_shift_reminders()
            await _process_outbox_batch(bot)
            await _process_feedback_requests(bot)
            await _process_button_removals(bot)
            # Отметка через бота: карточки запросов и переклички догоняют БД (сайт, QR).
            from tg_bot.checkin_sync import sync_all as sync_checkins
            await sync_checkins(bot)
        except Exception:
            logger.exception('Ошибка в цикле диспетчера уведомлений.')
        await asyncio.sleep(POLL_INTERVAL_SECONDS)
