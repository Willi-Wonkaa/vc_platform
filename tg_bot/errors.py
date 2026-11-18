"""Отбивки пользователю, если хендлер бота упал (регистрируется в bot.create_dispatcher).

Раньше при исключении бот молчал: человек не понимал, сработала ли кнопка. Теперь —
закрываем «часики» на кнопке, пишем понятный ответ, ошибку — в лог `vc.bot`.
"""
from asgiref.sync import sync_to_async

from blog.logging_utils import get_bot_logger
from tg_bot.templates_loader import render

logger = get_bot_logger(__name__)


async def on_error(event) -> bool:
    """Глобальный обработчик ошибок aiogram (`dp.errors`). Всегда True — ошибка обработана."""
    update = event.update
    # Лог ERROR уходит и в ops-канал, который пишет в БД — из async только через поток.
    await sync_to_async(logger.error)('Ошибка в хендлере бота: %r', event.exception, exc_info=event.exception)
    text = render('common/error_generic')
    try:
        if update.callback_query is not None:
            await update.callback_query.answer('Не получилось — попробуй ещё раз', show_alert=False)
            if update.callback_query.message is not None:
                await update.callback_query.message.answer(text)
        elif update.message is not None:
            await update.message.answer(text)
    except Exception:  # noqa: BLE001 — отбивка не должна ронять диспетчер
        logger.warning('Не удалось отправить пользователю отбивку об ошибке', exc_info=True)
    return True
