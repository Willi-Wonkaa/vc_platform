"""«Уже наш волонтёр? Подтверди аккаунт в ТГ» (решение 2026-11-14).

На странице входа три пути: регистрация, вход, подтверждение через бота. Бот по
deep-link ?start=volunteer показывает «Продолжить»; знакомому аккаунту сразу даёт
ссылку входа на сайт, гостя — ведёт через узнавание по прошлым заявкам (/login), после
«Да, это я» тоже присылает ссылку.
"""
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from asgiref.sync import async_to_sync
from django.test import TestCase, override_settings
from django.urls import reverse

from tg_bot import keyboards as kb
from tg_bot.handlers import common
from . import factories as f


@override_settings(TG_BOT_USERNAME='@vc_test_bot')
class LoginPageTests(TestCase):
    def test_three_ways_on_login_page(self):
        html = self.client.get(reverse('login')).content.decode()
        self.assertIn('Зарегистрироваться', html)
        self.assertIn('Войти', html)
        self.assertIn('Уже наш волонтёр?', html)
        self.assertIn('https://t.me/vc_test_bot?start=volunteer', html)


class FakeState:
    def __init__(self):
        self.data, self.state = {}, None

    async def update_data(self, **kw):
        self.data.update(kw)

    async def get_data(self):
        return dict(self.data)

    async def set_state(self, value):
        self.state = value

    async def clear(self):
        self.data, self.state = {}, None


def callback_for(tg_id, username='known'):
    message = SimpleNamespace(answer=AsyncMock(), edit_text=AsyncMock(), chat=SimpleNamespace(id=tg_id), bot=None)
    return SimpleNamespace(from_user=SimpleNamespace(id=tg_id, username=username), message=message,
                           answer=AsyncMock(), data='site_volunteer_go')


class BotSiteVolunteerTests(TestCase):
    def test_deep_link_shows_continue_button(self):
        markup = kb.site_volunteer_continue()
        self.assertEqual([b.callback_data for row in markup.inline_keyboard for b in row], ['site_volunteer_go'])

    def test_known_account_gets_login_link_right_away(self):
        f.make_user(telegram_id='7001', registration_status='registered')
        cb = callback_for(7001)
        with patch.object(common, '_send_web_login_link', new=AsyncMock()) as send:
            async_to_sync(common.cb_site_volunteer_go)(cb, FakeState())
        send.assert_awaited_once()

    def test_guest_goes_through_recognition_and_remembers_to_send_link(self):
        cb = callback_for(7002, username='newbie')
        state = FakeState()
        with patch.object(common, 'cmd_or_cb_tg_login', new=AsyncMock()) as login:
            async_to_sync(common.cb_site_volunteer_go)(cb, state)
        login.assert_awaited_once()
        self.assertTrue(state.data.get('site_login'))
