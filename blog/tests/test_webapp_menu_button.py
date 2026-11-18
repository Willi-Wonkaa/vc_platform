"""REQ-BOT-005: кнопка меню чата Mini App ставится при старте бота."""
import asyncio
from unittest import mock

from django.test import SimpleTestCase, override_settings

from tg_bot.commands import set_webapp_menu_button


def _bot(side_effect=None):
    bot = mock.MagicMock()
    bot.set_chat_menu_button = mock.AsyncMock(side_effect=side_effect)
    return bot


class WebappMenuButtonTests(SimpleTestCase):
    @override_settings(WEBAPP_URL='https://example.test/')
    def test_sets_menu_button_for_https(self):
        bot = _bot()
        self.assertTrue(asyncio.run(set_webapp_menu_button(bot)))
        button = bot.set_chat_menu_button.await_args.kwargs['menu_button']
        self.assertEqual(button.type, 'web_app')
        self.assertEqual(button.web_app.url, 'https://example.test/webapp/')

    @override_settings(WEBAPP_URL='http://127.0.0.1:8000')
    def test_skipped_for_http(self):
        bot = _bot()
        self.assertFalse(asyncio.run(set_webapp_menu_button(bot)))
        bot.set_chat_menu_button.assert_not_awaited()

    @override_settings(WEBAPP_URL='')
    def test_skipped_when_empty(self):
        bot = _bot()
        self.assertFalse(asyncio.run(set_webapp_menu_button(bot)))
        bot.set_chat_menu_button.assert_not_awaited()

    @override_settings(WEBAPP_URL='https://example.test')
    def test_network_error_only_logged(self):
        bot = _bot(side_effect=RuntimeError('proxy down'))
        self.assertFalse(asyncio.run(set_webapp_menu_button(bot)))
