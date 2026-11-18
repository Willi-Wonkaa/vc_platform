"""Отбивки пользователю, если в боте что-то сломалось.

Бизнес-смысл: человек нажал кнопку или написал команду, а хендлер упал — раньше бот
просто молчал, и человек не понимал, сработало ли. Теперь он получает понятный ответ
и подсказку, что делать, а ошибка пишется в лог. Если не отправилось фото QR —
человек получает ссылку на QR на сайте.
"""
from unittest.mock import AsyncMock, MagicMock, patch

from asgiref.sync import async_to_sync
from django.test import SimpleTestCase, override_settings

from tg_bot import errors


def _event(kind):
    update = MagicMock()
    update.message = None
    update.callback_query = None
    if kind == "message":
        update.message = MagicMock(answer=AsyncMock())
    else:
        update.callback_query = MagicMock(answer=AsyncMock(), message=MagicMock(answer=AsyncMock()))
    return MagicMock(update=update, exception=RuntimeError("boom"))


class ErrorReplyTests(SimpleTestCase):
    """REQ-BOT-001."""

    def test_failed_message_handler_gets_reply(self):
        ev = _event("message")
        handled = async_to_sync(errors.on_error)(ev)
        self.assertTrue(handled)
        text = ev.update.message.answer.await_args.args[0]
        self.assertIn("не получилось", text.lower())

    def test_failed_button_closes_spinner_and_explains(self):
        ev = _event("callback")
        async_to_sync(errors.on_error)(ev)
        ev.update.callback_query.answer.assert_awaited()          # кнопка не «висит»
        ev.update.callback_query.message.answer.assert_awaited()  # и есть объяснение в чате

    def test_reply_failure_does_not_raise(self):
        ev = _event("message")
        ev.update.message.answer.side_effect = RuntimeError("telegram down")
        self.assertTrue(async_to_sync(errors.on_error)(ev))


@override_settings(WEBAPP_URL="https://vc.example.ru")
class QrFallbackTests(SimpleTestCase):
    """REQ-BOT-002."""

    def test_photo_failure_falls_back_to_site_link(self):
        from aiogram.exceptions import TelegramNetworkError
        from tg_bot.handlers import common
        msg = MagicMock(answer=AsyncMock(), answer_photo=AsyncMock(side_effect=TelegramNetworkError(
            method=MagicMock(), message="upload failed")))
        msg.from_user.id = 1
        with patch.object(common.services, "qr_png_for_telegram", return_value=b"png"):
            async_to_sync(common.cmd_get_qr)(msg)
        text = msg.answer.await_args.args[0]
        self.assertIn("https://vc.example.ru", text)
