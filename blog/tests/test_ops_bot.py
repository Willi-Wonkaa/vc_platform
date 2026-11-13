"""Технический бот (2026-11-13): события пишутся там, где они происходят, а бот их
рассылает по темам; поток действий и история человека — из interaction_log.

Требования пользователя: деплой; регистрации; входы; критические ошибки, в т.ч.
сайт > 3 с (со всей информацией о человеке: IP, время, браузер…) и медленный/молчащий
бот; действия в реальном времени («время, пользователь (username), написал / нажал»)
и история конкретного человека отдельно по боту и платформе; нагрузка за время t.
Доступ — пока у любого, кто написал боту; потом вайт-лист."""
import logging
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import InteractionLog, OpsEvent, OpsSubscriber
from blog.services import ops_bot as svc
from blog.services import ops_events
from . import factories as f


class EventsTests(TestCase):
    def test_web_registration_and_login_are_reported(self):
        self.client.post(reverse('register'), {
            'first_name': 'Новый', 'last_name': 'Пользователь', 'middle_name': '', 'telegram_username': 'newbie',
            'phone': '+79990001122', 'birthday': '2000-01-01', 'login': 'newbie_login',
            'password': 'SecurePass123', 'password2': 'SecurePass123', 'pd_consent': 'on'})
        registration = OpsEvent.objects.get(kind='registration')
        self.assertIn('на сайте', registration.text)
        self.assertIn('@newbie', registration.text)
        login = OpsEvent.objects.get(kind='login')
        self.assertIn('логин/пароль', login.text)
        self.assertEqual(login.payload['ip'], '127.0.0.1')

    def test_bot_first_touch_is_a_registration(self):
        from blog.services.account_merge import get_or_create_telegram_user
        get_or_create_telegram_user('555000', 'fresh_one', first_name='Анна')
        get_or_create_telegram_user('555000', 'fresh_one', first_name='Анна')  # повтор — не регистрация
        self.assertEqual(OpsEvent.objects.filter(kind='registration').count(), 1)
        self.assertIn('в боте', OpsEvent.objects.get(kind='registration').text)

    def test_deploy_command(self):
        call_command('ops_notify', 'deploy', 'ok', 'abc1234', 'бот: новый техбот')
        event = OpsEvent.objects.get(kind='deploy')
        self.assertIn('abc1234', event.text)
        self.assertIn('успешен', event.text)

    def test_error_log_becomes_event_once_per_five_minutes(self):
        from blog.ops_logging import OpsAlertHandler
        OpsAlertHandler._last.clear()
        log = logging.getLogger('vc.web.views')
        log.error('Что-то сломалось: user=1')
        log.error('Что-то сломалось: user=1')
        self.assertEqual(OpsEvent.objects.filter(kind='error').count(), 1)
        self.assertIn('Что-то сломалось', OpsEvent.objects.get(kind='error').text)


class WebTrackingTests(TestCase):
    def setUp(self):
        self.user = f.make_user(telegram_username='ivan')
        self.client.force_login(self.user)

    def test_page_view_is_logged_with_user_and_ip(self):
        self.client.get(reverse('event_list'), HTTP_X_FORWARDED_FOR='10.1.2.3', HTTP_USER_AGENT='TestBrowser/1')
        item = InteractionLog.objects.get(source='web', user=self.user)
        self.assertIn('открыл', item.action)
        self.assertEqual((item.detail['ip'], item.detail['user_agent']), ('10.1.2.3', 'TestBrowser/1'))
        self.assertIsNotNone(item.duration_ms)

    def test_static_and_heartbeat_are_not_logged(self):
        self.client.post('/analytics/ping/')
        self.assertFalse(InteractionLog.objects.exists())

    def test_form_values_are_not_logged(self):
        self.client.post(reverse('login'), {'login': 'x', 'password': 'secret-pass-123'})
        item = InteractionLog.objects.get(source='web')
        self.assertNotIn('secret-pass-123', str(item.detail))
        self.assertIn('password', item.detail['form_fields'])

    def test_slow_response_is_reported_with_everything_known(self):
        with patch.object(ops_events, 'SLOW_MS', 0):
            self.client.get(reverse('event_list'), HTTP_X_FORWARDED_FOR='10.9.9.9')
        event = OpsEvent.objects.get(kind='error')
        self.assertIn('Сайт ответил', event.text)
        for key in ('ip', 'user_agent', 'time', 'path', 'session', 'user_id', 'duration_ms', 'status'):
            self.assertIn(key, event.payload)
        self.assertEqual(event.payload['ip'], '10.9.9.9')

    def test_slow_page_in_browser_is_reported(self):
        self.client.post(reverse('analytics_perf'), {'load_ms': '4200', 'page': '/events/', 'ttfb_ms': '3900'})
        event = OpsEvent.objects.get(kind='error')
        self.assertIn('4.2 с', event.text)
        self.assertEqual(event.payload['timing']['ttfb_ms'], '3900')
        self.client.post(reverse('analytics_perf'), {'load_ms': '800', 'page': '/'})
        self.assertEqual(OpsEvent.objects.filter(kind='error').count(), 1)


class BotTrackingTests(TestCase):
    def test_message_and_button_are_logged_with_label_and_duration(self):
        from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
        from tg_bot.middlewares import _record_interaction
        user = f.make_user(telegram_id='777', telegram_username='petya')
        sender = SimpleNamespace(id=777, username='petya')
        _record_interaction(SimpleNamespace(from_user=sender, text='/events', chat=SimpleNamespace(id=777)), 120)
        markup = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='📅 Подать заявку', callback_data='apply:5')]])
        callback = SimpleNamespace(from_user=sender, data='apply:5', message=SimpleNamespace(reply_markup=markup, chat=None))
        _record_interaction(callback, 3500)
        actions = list(InteractionLog.objects.filter(user=user, source='bot').order_by('pk').values_list('action', flat=True))
        self.assertEqual(actions, ['написал «/events»', 'нажал «📅 Подать заявку» [apply:5]'])
        self.assertIn('Бот ответил за 3.5 с', OpsEvent.objects.get(kind='error').text)


class OpsBotServiceTests(TestCase):
    def test_stranger_has_no_access(self):
        self.assertIsNone(svc.access(111, 'stranger'))
        self.assertFalse(OpsSubscriber.objects.filter(telegram_id='111').exists())

    def test_owner_is_whitelisted_by_migration_and_bound_on_first_message(self):
        subscriber = svc.access(500, 'Willy_jasmine_lover', 'Вилли')
        self.assertIsNotNone(subscriber)
        self.assertEqual(subscriber.telegram_id, '500')
        self.assertIsNotNone(svc.access(500, ''))  # дальше — по id, даже без ника

    def test_allow_and_deny_by_username(self):
        svc.access(500, 'willy_jasmine_lover')
        self.assertIn('добавлен', svc.allow('@New_Dev', '@willy_jasmine_lover'))
        self.assertIsNotNone(svc.access(777, 'new_dev'))
        self.assertIn('@new_dev', svc.access_text())
        self.assertIn('доступ снят', svc.deny('@new_dev', 'willy_jasmine_lover'))
        self.assertIsNone(svc.access(777, 'new_dev'))
        self.assertIn('Себя убрать нельзя', svc.deny('@willy_jasmine_lover', 'willy_jasmine_lover'))
        self.assertNotIn('@new_dev', svc.access_text())

    @override_settings(OPS_BOT_WHITELIST={'222', 'teamlead'})
    def test_env_whitelist_by_id_or_nick(self):
        self.assertIsNotNone(svc.access(222))
        self.assertIsNotNone(svc.access(333, 'TeamLead'))

    def test_topics_toggle_independently(self):
        subscriber = svc.access(500, 'willy_jasmine_lover')
        svc.toggle(subscriber, 'activity')
        subscriber.refresh_from_db()
        self.assertFalse(subscriber.wants('activity'))
        self.assertTrue(subscriber.wants('error'))
        self.assertIn('▫️ Действия пользователей', svc.settings_text(subscriber))

    def test_load_counts_requests_and_unique_users(self):
        a, b = f.make_user(), f.make_user()
        for user in (a, a, b):
            ops_events.track_bot_update(user=user, telegram_id=user.telegram_id, username='', kind='message', text='/start')
        old = InteractionLog.objects.create(source='bot', telegram_id='1', action='старое')
        InteractionLog.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=2))
        text = svc.load_text('1h')
        self.assertIn('апдейтов <b>3</b>, уникальных людей <b>2</b>', text)

    def test_history_is_separate_for_bot_and_platform(self):
        user = f.make_user(telegram_username='kate')
        ops_events.track_bot_update(user=user, telegram_id=user.telegram_id, username='kate', kind='message', text='привет')
        self.client.force_login(user)
        self.client.get(reverse('event_list'))
        bot_text, _ = svc.history_page(user, 'bot')
        web_text, _ = svc.history_page(user, 'web')
        self.assertIn('написал «привет»', bot_text)
        self.assertNotIn('открыл', bot_text)
        self.assertIn('открыл', web_text)
        name, content = svc.history_file(user, 'web')
        self.assertIn('IP 127.0.0.1', content.decode('utf-8'))

    def test_find_user_by_nick_phone_and_name(self):
        from data_base import data_controller as dc
        user = f.make_user(telegram_username='Masha', phone='+79161234567', first_name='Мария', last_name='Кузина')
        self.assertEqual(dc.find_users('@masha'), [user])
        self.assertEqual(dc.find_users('8 (916) 123-45-67'), [user])
        self.assertEqual(dc.find_users('Кузина Мария'), [user])

    def test_activity_line_has_time_user_and_action(self):
        user = f.make_user(telegram_username='oleg', first_name='Олег', last_name='Сидоров')
        ops_events.track_bot_update(user=user, telegram_id=user.telegram_id, username='oleg', kind='message', text='/myapps')
        [line] = svc.activity_lines(list(InteractionLog.objects.all()))
        self.assertIn('Олег Сидоров (@oleg', line)
        self.assertIn('написал «/myapps»', line)


class SenderTests(TestCase):
    def test_backlog_after_downtime_is_trimmed(self):
        from ops_bot import sender
        for i in range(sender.BACKLOG_LIMIT + 5):
            ops_events.emit('login', f'вход {i}')
        events, skipped = sender._take_events()
        self.assertEqual((len(events), skipped), (sender.BACKLOG_LIMIT, 5))
        self.assertIn('вход 5', events[0][2])


class OpsToolsTests(TestCase):
    def test_users_list_shows_telegram_name_and_nick(self):
        user = f.make_user(telegram_username='zhenya', first_name='Евгения', last_name='Рогова')
        ops_events.track_bot_update(user=user, telegram_id=user.telegram_id, username='zhenya', kind='message',
                                    text='/start', tg_name='Женя 🌸')
        head, items, more = svc.users_page(0)
        self.assertEqual(items[0][:2], (user.pk, 'Женя 🌸 · @zhenya'))
        self.assertFalse(more)

    def test_server_stats(self):
        text = svc.system_text()
        for part in ('CPU', 'RAM', 'Диск', 'база'):
            self.assertIn(part, text)

    def test_backup_is_a_checked_zip_and_daily_once_a_day(self):
        import tempfile
        import zipfile
        from datetime import datetime
        from zoneinfo import ZoneInfo
        from blog.services import backup
        with tempfile.TemporaryDirectory() as tmp, override_settings(BACKUP_DIR=tmp):
            if 'sqlite3' not in backup.settings.DATABASES['default']['ENGINE']:
                self.skipTest('только SQLite')
            path = backup.make_backup('manual')
            with zipfile.ZipFile(path) as zf:
                self.assertIn('db.sqlite3', zf.namelist())
            msk = ZoneInfo('Europe/Moscow')
            self.assertFalse(backup.daily_due(datetime(2026, 11, 13, 22, 0, tzinfo=msk)))
            evening = datetime(2026, 11, 13, 23, 56, tzinfo=msk)
            self.assertTrue(backup.daily_due(evening))
            (backup.backup_dir('daily') / 'vc-db-2026-11-13_23-55.zip').write_bytes(b'x')
            self.assertFalse(backup.daily_due(evening))
