"""Иконки «был на сайте / начинал диалог с ботом» у имени в профиле (REQ-UI-002)."""
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import BotSessionPing, InteractionLog
from blog.services import impersonation
from blog.services.user_presence import user_presence
from . import factories as f

SITE_ON = 'presence-icon--site is-on'
SITE_OFF = 'presence-icon--site is-off'
BOT_ON = 'presence-icon--bot is-on'
BOT_OFF = 'presence-icon--bot is-off'


class UserPresenceServiceTests(TestCase):
    """REQ-UI-002: откуда берём «был на сайте» и «писал боту»."""

    def test_new_user_has_nothing(self):
        """REQ-UI-002: новый человек без входов — ни сайта, ни бота."""
        p = user_presence(f.make_user())
        self.assertFalse(p['site']['active'])
        self.assertFalse(p['bot']['active'])
        self.assertEqual(p['site']['title'], 'На сайт ни разу не заходил(а)')
        self.assertEqual(p['bot']['title'], 'С ботом диалога не было')

    def test_last_login_means_site(self):
        """REQ-UI-002: был вход на сайт (last_login) — сайт «был(а)» с датой."""
        user = f.make_user(last_login=timezone.now())
        p = user_presence(user)
        self.assertTrue(p['site']['active'])
        self.assertTrue(p['site']['title'].startswith('На сайте: был(а), последний раз '))

    def test_web_interaction_means_site(self):
        """REQ-UI-002: запись журнала сайта (без last_login) — тоже визит."""
        user = f.make_user()
        InteractionLog.objects.create(source='web', user=user, action='открыл /')
        self.assertTrue(user_presence(user)['site']['active'])

    def test_impersonated_web_interaction_is_not_a_visit(self):
        """REQ-UI-002: действия техадмина «под пользователем» визитом человека не считаются."""
        user = f.make_user()
        InteractionLog.objects.create(source='web', user=user, action='открыл /', detail={'impersonated_by': 1})
        self.assertFalse(user_presence(user)['site']['active'])

    def test_bot_ping_means_bot(self):
        """REQ-UI-002: апдейт в боте (BotSessionPing) — диалог начат."""
        user = f.make_user()
        BotSessionPing.objects.create(user=user)
        p = user_presence(user)
        self.assertTrue(p['bot']['active'])
        self.assertTrue(p['bot']['title'].startswith('Бот: диалог начат '))

    def test_bot_interaction_by_telegram_id_means_bot(self):
        """REQ-UI-002: писал боту до регистрации (лог только с telegram_id) — тоже считается."""
        user = f.make_user(telegram_id='777000111')
        InteractionLog.objects.create(source='bot', user=None, telegram_id='777000111', action='написал «/start»')
        self.assertTrue(user_presence(user)['bot']['active'])

    def test_numeric_telegram_id_alone_is_not_bot(self):
        """REQ-UI-002: цифровой telegram_id без активности в боте (Login Widget) — диалога нет."""
        self.assertFalse(user_presence(f.make_user(telegram_id='555000222'))['bot']['active'])

    def test_synthetic_web_id_is_not_bot(self):
        """REQ-UI-002: служебный web:* telegram_id не делает «бот» цветным, даже если совпал в логе."""
        user = f.make_user(telegram_id='web:someone')
        InteractionLog.objects.create(source='bot', user=None, telegram_id='web:someone', action='?')
        self.assertFalse(user_presence(user)['bot']['active'])

    def test_telegram_verified_means_bot(self):
        """REQ-UI-002: Telegram подтверждён через бота — диалог с ботом был."""
        self.assertTrue(user_presence(f.make_user(telegram_verified=True))['bot']['active'])


@override_settings(ANALYTICS_ADMIN_TG_IDS=['900900900'])
class ImpersonationKeepsLastLoginTests(TestCase):
    """REQ-UI-002 / REQ-ADM-001: вход техадмина под человеком не превращает его в «был на сайте»."""

    def test_impersonation_does_not_touch_last_login(self):
        """REQ-UI-002: last_login цели после входа техадмина под ней не меняется."""
        admin = f.make_user(telegram_id='900900900')
        target = f.make_user()
        self.client.force_login(admin)
        request = self.client.get(reverse('profile_detail', args=[target.id])).wsgi_request
        impersonation.start(request, admin, target.id)
        target.refresh_from_db()
        self.assertIsNone(target.last_login)
        self.assertFalse(user_presence(target)['site']['active'])


class ProfilePresenceIconsTests(TestCase):
    """REQ-UI-002: кто видит иконки на профиле."""

    def setUp(self):
        self.target = f.make_user()

    def _page(self, viewer, target=None):
        self.client.force_login(viewer)
        return self.client.get(reverse('profile_detail', args=[(target or self.target).id])).content.decode()

    def test_manager_sees_grey_icons_for_new_user(self):
        """REQ-UI-002: менеджер на профиле нового человека видит обе иконки серыми."""
        html = self._page(f.make_manager())
        self.assertIn(SITE_OFF, html)
        self.assertIn(BOT_OFF, html)
        self.assertIn('На сайт ни разу не заходил(а)', html)
        self.assertIn('С ботом диалога не было', html)

    def test_manager_sees_colored_icons_after_activity(self):
        """REQ-UI-002: после визита на сайт и сообщения боту — обе иконки цветные."""
        InteractionLog.objects.create(source='web', user=self.target, action='открыл /')
        BotSessionPing.objects.create(user=self.target)
        html = self._page(f.make_manager())
        self.assertIn(SITE_ON, html)
        self.assertIn(BOT_ON, html)

    def test_synthetic_web_id_keeps_bot_grey(self):
        """REQ-UI-002: у веб-аккаунта (web:*) бот остаётся серым."""
        target = f.make_user(telegram_id='web:webonly')
        html = self._page(f.make_manager(), target)
        self.assertIn(BOT_OFF, html)

    @override_settings(ANALYTICS_ADMIN_TG_IDS=['900900901'])
    def test_tech_admin_sees_icons(self):
        """REQ-UI-002: техадмин видит иконки."""
        self.assertIn('presence-icon--site', self._page(f.make_user(telegram_id='900900901')))

    def test_volunteer_does_not_see_icons(self):
        """REQ-UI-002: волонтёр на чужом профиле иконок не видит."""
        self.assertNotIn('presence-icon', self._page(f.make_user()))

    def test_team_leader_does_not_see_icons(self):
        """REQ-UI-002: тимлид иконок не видит."""
        self.assertNotIn('presence-icon', self._page(f.make_team_leader()))

    def test_manager_on_own_profile_does_not_see_icons(self):
        """REQ-UI-002: на своём профиле иконок нет даже у менеджера."""
        manager = f.make_manager()
        self.assertNotIn('presence-icon', self._page(manager, manager))
