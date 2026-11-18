"""«Изменить пароль» в боте (REQ-BOT-004): отмена, существующий логин, слабый пароль, кнопки меню."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from asgiref.sync import async_to_sync
from django.test import TestCase

from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage

from tg_bot import keyboards as kb, services
from tg_bot.handlers import web_access as h
from tg_bot.states import WebCredentials
from . import factories as f


def make_message(user, text):
    m = MagicMock()
    m.text = text
    m.from_user = SimpleNamespace(id=user.telegram_id, username=None)
    m.answer = AsyncMock()
    m.delete = AsyncMock()
    return m


class WebAccessTests(TestCase):
    def setUp(self):
        self.user = f.make_user(telegram_id=777001)
        self.user.set_password('oldpass1')
        self.user.login = ''
        self.user.save()
        self.state = FSMContext(MemoryStorage(), StorageKey(bot_id=1, chat_id=1, user_id=1))

    def run_(self, fn, text):
        msg = make_message(self.user, text)
        async_to_sync(fn)(msg, self.state)
        return msg

    def state_name(self):
        return async_to_sync(self.state.get_state)()

    def pw_ok(self, raw):
        self.user.refresh_from_db()
        return self.user.check_password(raw)

    def test_old_and_new_button_text_start_flow(self):
        for text in (kb.WEB_ACCESS_BUTTON, '🔐 Доступ к сайту'):
            async_to_sync(self.state.clear)()
            self.run_(h.cmd_webaccess, text)
            self.assertEqual(self.state_name(), WebCredentials.waiting_login.state)
        self.assertEqual(kb.WEB_ACCESS_BUTTON, '🔑 Изменить пароль')

    def test_cancel_clears_state_and_keeps_password(self):
        self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        self.run_(h.webaccess_got_login, 'newlogin')
        self.assertEqual(self.state_name(), WebCredentials.waiting_password.state)
        msg = self.run_(h.webaccess_got_password, 'Отмена')
        self.assertIsNone(self.state_name())
        self.assertIn('пароль прежний', msg.answer.call_args.args[0])
        self.assertTrue(self.pw_ok('oldpass1'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.login or '', '')

    def test_cancel_command_and_inline_button(self):
        self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        self.run_(h.webaccess_got_login, '/cancel')
        self.assertIsNone(self.state_name())
        self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        cb = MagicMock()
        cb.answer = AsyncMock()
        cb.from_user = SimpleNamespace(id=self.user.telegram_id, username=None)
        cb.message = make_message(self.user, '')
        cb.message.edit_reply_markup = AsyncMock()
        async_to_sync(h.cb_webaccess_cancel)(cb, self.state)
        self.assertIsNone(self.state_name())
        self.assertTrue(self.pw_ok('oldpass1'))

    def test_existing_login_asks_only_password(self):
        self.user.login = 'ivan'
        self.user.save()
        msg = self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        self.assertEqual(self.state_name(), WebCredentials.waiting_password.state)
        self.assertIn('ivan', msg.answer.call_args.args[0])
        self.run_(h.webaccess_got_password, 'brandnew1')
        self.assertIsNone(self.state_name())
        self.assertTrue(self.pw_ok('brandnew1'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.login, 'ivan')

    def test_weak_password_rejected(self):
        self.user.login = 'ivan'
        self.user.save()
        self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        for bad in ('abc', 'IVAN', 'ivan'):
            self.run_(h.webaccess_got_password, bad)
            self.assertEqual(self.state_name(), WebCredentials.waiting_password.state)
            self.assertTrue(self.pw_ok('oldpass1'))
        self.assertIsNotNone(services.validate_password('12345', ''))
        self.assertIsNone(services.validate_password('123456', 'ivan'))

    def test_menu_button_is_not_login_nor_password(self):
        self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        self.run_(h.webaccess_got_login, '📅 Мероприятия')
        self.assertIsNone(self.state_name())
        self.user.refresh_from_db()
        self.assertEqual(self.user.login or '', '')
        self.run_(h.cmd_webaccess, kb.WEB_ACCESS_BUTTON)
        self.run_(h.webaccess_got_login, 'newlogin')
        self.run_(h.webaccess_got_password, '📊 Статистика')
        self.assertIsNone(self.state_name())
        self.assertTrue(self.pw_ok('oldpass1'))
