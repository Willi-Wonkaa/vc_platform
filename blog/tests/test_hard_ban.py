"""Стоп-лист «не работаем с …» (REQ-ROLE-005).

Бизнес-смысл: есть люди, с которыми центр не работает ни при каких обстоятельствах. Они
не должны даже комфортно попробовать систему: бот отвечает им стандартной отбивкой и
ничего не делает, на сайт не пускает ни один путь входа, уведомления не уходят. Это
отдельный список — обычный чёрный список (`status='blacklisted'`) работает как раньше.
"""
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from asgiref.sync import async_to_sync
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import BotOutbox, HardBan, User
from blog.services import hard_ban
from blog.services.web_auth import issue_auth_token
from tg_bot.middlewares import HardBanMiddleware
from . import factories as f
from .react_payloads import payload
from .test_auth_flows import BOT_TOKEN, _login_widget_payload, _webapp_init_data

TECH_ID = '777000777'


def _update(kind='message'):
    upd = SimpleNamespace(message=None, callback_query=None)
    if kind == 'message':
        upd.message = MagicMock(answer=AsyncMock())
    else:
        upd.callback_query = MagicMock(answer=AsyncMock())
    return upd


def _run_bot(tg_id, username, kind='message'):
    """Прогоняет апдейт через middleware стоп-листа; возвращает (update, handler)."""
    upd = _update(kind)
    handler = AsyncMock(return_value='handled')
    data = {'event_from_user': SimpleNamespace(id=tg_id, username=username)}
    async_to_sync(HardBanMiddleware())(handler, upd, data)
    return upd, handler


@override_settings(ANALYTICS_ADMIN_TG_IDS=[TECH_ID])
class HardBanManagementTests(TestCase):
    """REQ-ROLE-005: список ведут только менеджер и техадмин."""

    def setUp(self):
        self.manager = f.make_manager()
        self.tech = f.make_user(telegram_id=TECH_ID)
        self.volunteer = f.make_user()
        self.team_lead = f.make_team_leader()

    def test_manager_adds_several_usernames_normalized_and_links_existing_user(self):
        """REQ-ROLE-005: ники через пробел/запятую/строки, «@» и регистр не важны; найденный пользователь связан."""
        target = f.make_user(telegram_username='Bad_Guy', telegram_id='5550001')
        self.client.force_login(self.manager)
        r = self.client.post(reverse('hard_ban_add'), {'usernames': '@BAD_guy, other_one\n@third_one third_one',
                                                       'note': 'конфликт на смене'})
        self.assertEqual(r.status_code, 302)
        names = set(HardBan.objects.values_list('telegram_username', flat=True))
        self.assertEqual(names, {'bad_guy', 'other_one', 'third_one'})
        ban = HardBan.objects.get(telegram_username='bad_guy')
        self.assertEqual(ban.user, target)
        self.assertEqual(ban.telegram_id, '5550001')
        self.assertEqual(ban.added_by, self.manager)
        self.assertEqual(ban.note, 'конфликт на смене')

    def test_duplicate_username_not_added_twice(self):
        """REQ-ROLE-005: уникальность по нику."""
        self.client.force_login(self.manager)
        self.client.post(reverse('hard_ban_add'), {'usernames': 'dup_nick'})
        self.client.post(reverse('hard_ban_add'), {'usernames': '@DUP_NICK'})
        self.assertEqual(HardBan.objects.filter(telegram_username='dup_nick').count(), 1)

    def test_tech_admin_can_add_and_delete(self):
        """REQ-ROLE-005: техадмин управляет списком."""
        self.client.force_login(self.tech)
        self.client.post(reverse('hard_ban_add'), {'usernames': 'tech_nick'})
        ban = HardBan.objects.get(telegram_username='tech_nick')
        r = self.client.post(reverse('hard_ban_delete', args=[ban.id]))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(HardBan.objects.exists())

    def test_volunteer_and_team_lead_forbidden(self):
        """REQ-ROLE-005: волонтёр и тимлид — 403 на просмотр, добавление и удаление."""
        ban = HardBan.objects.create(telegram_username='keep_me', note='секрет')
        for user in (self.volunteer, self.team_lead):
            self.client.force_login(user)
            self.assertEqual(self.client.post(reverse('hard_ban_add'), {'usernames': 'x_nick'}).status_code, 403)
            self.assertEqual(self.client.post(reverse('hard_ban_delete', args=[ban.id])).status_code, 403)
            r = self.client.get(reverse('hard_ban_list'), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            self.assertEqual(r.status_code, 403)
            self.assertNotIn('секрет', r.content.decode())
        self.assertTrue(HardBan.objects.filter(pk=ban.pk).exists())
        self.assertFalse(HardBan.objects.filter(telegram_username='x_nick').exists())

    def test_reason_visible_to_manager_in_panel(self):
        """REQ-ROLE-005: причина видна менеджеру в панели настроек."""
        HardBan.objects.create(telegram_username='seen_nick', note='причина-для-менеджера')
        self.client.force_login(self.manager)
        r = self.client.get(reverse('hard_ban_list'), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        row = payload(self, r, 'runc-react-settings-hard-ban')['rows'][0]
        self.assertEqual(row['note'], 'причина-для-менеджера')
        self.assertEqual(row['nick'], 'seen_nick')

    def test_settings_hub_has_tab(self):
        """REQ-ROLE-005: раздел — в хабе настроек."""
        self.client.force_login(self.manager)
        r = self.client.get(reverse('settings') + '?tab=hard_ban')
        data = payload(self, r)
        self.assertEqual(data['active'], 'hard_ban')
        self.assertIn(('hard_ban', 'Стоп-лист'), {(tab['key'], tab['title']) for tab in data['tabs']})


class HardBanBotTests(TestCase):
    """REQ-ROLE-005: бот отвечает отбивкой и не пропускает апдейт к хендлерам."""

    def test_banned_by_username_gets_reply_and_handler_not_called(self):
        """REQ-ROLE-005: совпадение по нику (регистр не важен) → отбивка, хендлер не вызван, id запомнен."""
        HardBan.objects.create(telegram_username='bad_guy')
        upd, handler = _run_bot(424242, 'Bad_Guy')
        handler.assert_not_awaited()
        text = upd.message.answer.await_args.args[0]
        self.assertIn('не можем вам ничем помочь', text)
        self.assertEqual(HardBan.objects.get().telegram_id, '424242')

    def test_banned_by_id_after_username_change(self):
        """REQ-ROLE-005: смена ника бан не снимает — держится по telegram_id."""
        HardBan.objects.create(telegram_username='old_nick', telegram_id='515151')
        upd, handler = _run_bot(515151, 'brand_new_nick')
        handler.assert_not_awaited()
        upd.message.answer.assert_awaited()

    def test_repeat_within_interval_is_silent(self):
        """REQ-ROLE-005: повторно в течение интервала — без спама, но апдейт всё равно не обрабатывается."""
        HardBan.objects.create(telegram_username='spammer')
        _run_bot(616161, 'spammer')
        upd, handler = _run_bot(616161, 'spammer')
        handler.assert_not_awaited()
        upd.message.answer.assert_not_awaited()
        # Интервал прошёл — снова отвечаем.
        HardBan.objects.update(last_replied_at=timezone.now() - timedelta(hours=2))
        upd, _ = _run_bot(616161, 'spammer')
        upd.message.answer.assert_awaited()

    def test_callback_answered_without_processing(self):
        """REQ-ROLE-005: на нажатие кнопки — answer_callback_query, хендлер не вызван."""
        HardBan.objects.create(telegram_username='clicker')
        upd, handler = _run_bot(717171, 'clicker', kind='callback')
        handler.assert_not_awaited()
        upd.callback_query.answer.assert_awaited()

    def test_regular_user_passes_through(self):
        """REQ-ROLE-005: остальные апдейты обрабатываются как обычно."""
        HardBan.objects.create(telegram_username='someone_else')
        upd, handler = _run_bot(818181, 'good_person')
        handler.assert_awaited()
        upd.message.answer.assert_not_awaited()

    def test_new_owner_of_old_nick_not_banned(self):
        """REQ-ROLE-005: если ник у записи уже привязан к другому telegram_id — новый владелец ника не забанен."""
        HardBan.objects.create(telegram_username='taken_nick', telegram_id='111')
        _, handler = _run_bot(222, 'taken_nick')
        handler.assert_awaited()

    def test_outbox_not_sent_to_banned(self):
        """REQ-ROLE-005: уведомления из очереди человеку из стоп-листа не уходят."""
        from tg_bot.services import fetch_pending_outbox
        user = f.make_user(telegram_id='929292', telegram_username='quiet_one')
        HardBan.objects.create(telegram_username='quiet_one', user=user)
        banned_item = BotOutbox.objects.create(chat_id='929292', text='привет')
        ok_item = BotOutbox.objects.create(chat_id='939393', text='привет')
        items = fetch_pending_outbox()
        self.assertEqual([i.id for i in items], [ok_item.id])
        banned_item.refresh_from_db()
        self.assertEqual(banned_item.status, 'failed')


@override_settings(TG_BOT_TOKEN=BOT_TOKEN)
class HardBanWebLoginTests(TestCase):
    """REQ-ROLE-005: на сайт не входит никаким способом, активная сессия разлогинивается."""

    def setUp(self):
        self.user = f.make_user(telegram_id='343434', telegram_username='banned_web', login='banned', system_username='banned')
        self.user.set_password('correct-pass')
        self.user.save()
        hard_ban.add_usernames('banned_web')

    def _assert_not_logged_in(self):
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_password_login_denied(self):
        """REQ-ROLE-005: логин/пароль."""
        r = self.client.post(reverse('login'), {'login': 'banned', 'password': 'correct-pass'})
        self.assertEqual(r.status_code, 403)
        self.assertIn('не можем вам ничем помочь', payload(self, r, status=403)['message'])
        self._assert_not_logged_in()

    def test_login_widget_denied(self):
        """REQ-ROLE-005: Telegram Login Widget — по id и по нику (новый человек, аккаунт не создаётся)."""
        r = self.client.get(reverse('telegram_login_callback'), _login_widget_payload(343434, username='renamed'))
        self.assertEqual(r.status_code, 403)
        self._assert_not_logged_in()
        HardBan.objects.create(telegram_username='widget_nick')
        r = self.client.get(reverse('telegram_login_callback'), _login_widget_payload(565656, username='Widget_Nick'))
        self.assertEqual(r.status_code, 403)
        self._assert_not_logged_in()
        self.assertFalse(User.objects.filter(telegram_id='565656').exists())
        self.assertEqual(HardBan.objects.get(telegram_username='widget_nick').telegram_id, '565656')

    def test_mini_app_denied(self):
        """REQ-ROLE-005: Mini App."""
        r = self.client.post(reverse('webapp_auth'), {'init_data': _webapp_init_data(343434, username='x_y_z')})
        self.assertEqual(r.status_code, 403)
        self._assert_not_logged_in()

    def test_bot_link_denied(self):
        """REQ-ROLE-005: одноразовая ссылка из бота."""
        token = issue_auth_token(self.user)
        r = self.client.get(reverse('tg_link_login', args=[token.token]))
        self.assertEqual(r.status_code, 403)
        self._assert_not_logged_in()

    def test_registration_with_banned_username_denied(self):
        """REQ-ROLE-005: веб-регистрация с ником из стоп-листа."""
        HardBan.objects.create(telegram_username='fresh_banned')
        before = User.objects.count()
        r = self.client.post(reverse('register'), {
            'first_name': 'Иван', 'last_name': 'Иванов', 'middle_name': '', 'telegram_username': '@Fresh_Banned',
            'phone': '+79001112233', 'birthday': '2000-01-01', 'login': 'fresh_login',
            'password': 'SecurePass123', 'password2': 'SecurePass123', 'pd_consent': 'on',
        })
        self.assertEqual(r.status_code, 403)
        self.assertEqual(User.objects.count(), before)

    def test_active_session_logged_out(self):
        """REQ-ROLE-005: уже открытая сессия гаснет при следующем запросе."""
        other = f.make_user(telegram_username='later_banned')
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)
        hard_ban.add_usernames('later_banned')
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.status_code, 403)
        self._assert_not_logged_in()

    def test_regular_blacklist_unchanged(self):
        """REQ-ROLE-005: обычный чёрный список работает как раньше (редирект на вход с сообщением)."""
        bl = f.make_user(login='blk', system_username='blk', status='blacklisted')
        bl.set_password('correct-pass')
        bl.save()
        r = self.client.post(reverse('login'), {'login': 'blk', 'password': 'correct-pass'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Доступ ограничен')
        self.assertFalse(hard_ban.is_user_banned(bl))
