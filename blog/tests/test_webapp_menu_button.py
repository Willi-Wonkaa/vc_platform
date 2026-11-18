"""REQ-BOT-005 (2026-11-18): Mini App из бота убран — кнопки «Личный кабинет» нет ни в меню,
ни в кнопке меню чата; при старте бот возвращает стандартную кнопку меню."""
import asyncio
from unittest import mock

from django.test import SimpleTestCase, override_settings

from tg_bot import keyboards as kb
from tg_bot.commands import reset_chat_menu_button


def _bot(side_effect=None):
    bot = mock.MagicMock()
    bot.set_chat_menu_button = mock.AsyncMock(side_effect=side_effect)
    return bot


class ChatMenuButtonTests(SimpleTestCase):
    def test_resets_to_default_menu_button(self):
        bot = _bot()
        self.assertTrue(asyncio.run(reset_chat_menu_button(bot)))
        self.assertEqual(bot.set_chat_menu_button.await_args.kwargs['menu_button'].type, 'default')

    def test_network_error_only_logged(self):
        self.assertFalse(asyncio.run(reset_chat_menu_button(_bot(side_effect=RuntimeError('proxy down')))))

    @override_settings(WEBAPP_URL='https://example.test')
    def test_no_web_app_button_in_menus(self):
        rows = kb.main_menu(True, True).keyboard + kb.guest_menu().keyboard
        self.assertFalse([b.text for row in rows for b in row if b.web_app])
