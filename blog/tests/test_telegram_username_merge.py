"""Один Telegram-username — один человек (решение 2026-11-13).

Пришёл из Telegram (бот, вход через Telegram на сайте) и в базе есть человек с тем же
username — это он: заходит в ТОТ ЖЕ аккаунт (с историей), а не в новый гостевой.
Telegram сам подтверждает владение username. С сайта (регистрация с уже известным
username) новый аккаунт не создаётся — даём ссылку в бота, он входит там."""
from django.test import TestCase, override_settings
from django.urls import reverse

from blog.models import User, Participation
from tg_bot import services
from . import factories as f


class BotStartJoinsExistingAccountTests(TestCase):
    def setUp(self):
        self.old = f.make_user(telegram_id='legacy:abc', telegram_username='Ivan_Run', first_name='Иван', last_name='Петров')
        self.shift = f.make_shift(f.make_event())
        f.make_participation(self.old, self.shift, hours=6)

    def test_first_start_binds_telegram_to_existing_account(self):
        user, created = services.get_or_create_user(555001, 'ivan_run')
        self.assertFalse(created)
        self.assertEqual(user.pk, self.old.pk)
        self.old.refresh_from_db()
        self.assertEqual(self.old.telegram_id, '555001')
        self.assertTrue(self.old.telegram_verified)
        self.assertEqual(User.objects.filter(telegram_username__iexact='ivan_run').count(), 1)

    def test_previously_created_empty_guest_is_merged_into_history_account(self):
        guest = User.objects.create(telegram_id='555001', telegram_username='ivan_run', registration_status='guest')
        user, _ = services.get_or_create_user(555001, 'ivan_run')
        self.assertEqual(user.pk, self.old.pk)
        self.assertFalse(User.objects.filter(pk=guest.pk).exists())
        self.assertTrue(Participation.objects.filter(user=self.old, event_day=self.shift).exists())

    def test_username_stored_with_at_sign_matches(self):
        User.objects.filter(pk=self.old.pk).update(telegram_username='@Ivan_Run')
        user, _ = services.get_or_create_user(555001, 'ivan_run')
        self.assertEqual(user.pk, self.old.pk)

    def test_duplicate_imports_with_same_username_become_one(self):
        twin = f.make_user(telegram_id='legacy:def', telegram_username='ivan_run')
        user, _ = services.get_or_create_user(555001, 'ivan_run')
        self.assertEqual(user.pk, self.old.pk)  # где больше истории
        self.assertFalse(User.objects.filter(pk=twin.pk).exists())

    def test_account_of_another_real_telegram_is_not_taken(self):
        User.objects.filter(pk=self.old.pk).update(telegram_id='999999')  # username сменил владельца
        user, created = services.get_or_create_user(555001, 'ivan_run')
        self.assertTrue(created)
        self.assertNotEqual(user.pk, self.old.pk)

    def test_no_username_no_magic(self):
        user, created = services.get_or_create_user(555002, None)
        self.assertTrue(created)


@override_settings(TG_BOT_USERNAME='runc_vc_bot')
class WebRegistrationWithKnownUsernameTests(TestCase):
    def test_known_username_sends_to_bot_instead_of_new_account(self):
        f.make_user(telegram_id='legacy:abc', telegram_username='ivan_run')
        response = self.client.post(reverse('register'), dict(
            last_name='Петров', first_name='Иван', telegram_username='@Ivan_Run', phone='+79001112233',
            birthday='2000-01-01', login='ivan_new', password='Str0ng!pass', password2='Str0ng!pass', pd_consent='on'))
        self.assertFalse(User.objects.filter(login='ivan_new').exists())
        self.assertContains(response, 'https://t.me/runc_vc_bot?start=weblogin')
