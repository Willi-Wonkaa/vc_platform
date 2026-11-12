"""Подтверждение личности через Telegram после веб-регистрации и объединение аккаунтов.

Человек регистрируется на сайте, а его Telegram/телефон уже есть в базе (старый профиль
из бота или импорта с историей мероприятий). Сайт предлагает подтвердить личность через
бота; в боте он жмёт «Да, это я» — новый веб-аккаунт вливается в старый: история
остаётся, логин/пароль и только что введённые данные переходят в старый профиль, а
сессия на сайте продолжается уже под ним. Главный признак — Telegram-username."""
from django.test import TestCase, override_settings
from django.urls import reverse

from blog.models import User, UserConsent, Participation
from blog.services.telegram_verify import issue_verify_token, confirm_verify_token
from . import factories as f


def register(client, **extra):
    # Username в форме — с опечаткой: совпадение со старым профилем по телефону. Полное
    # совпадение username отправляет сразу в бота (test_telegram_username_merge).
    data = dict(last_name='Петрова', first_name='Анна', telegram_username='anna_typo',
                phone='+7 900 123-45-67', birthday='2001-02-03', login='anna_web',
                password='Str0ng!pass', password2='Str0ng!pass', pd_consent='on')
    data.update(extra)
    return client.post(reverse('register'), data)


@override_settings(TG_BOT_USERNAME='runc_vc_bot')
class RegistrationOffersTelegramConfirmationTests(TestCase):
    def test_known_telegram_username_leads_to_confirmation_page(self):
        f.make_user(telegram_id='777001', telegram_username='Anna_Run', first_name='Анна', last_name='Петрова', phone='+79001234567')
        response = register(self.client)
        self.assertRedirects(response, reverse('account_link'), fetch_redirect_response=False)
        page = self.client.get(reverse('account_link')).content.decode()
        self.assertIn(reverse('verify_telegram_start'), page)

    def test_unknown_person_goes_straight_in(self):
        response = register(self.client)
        self.assertNotEqual(response['Location'], reverse('account_link'))


class MergeOnTelegramConfirmationTests(TestCase):
    def setUp(self):
        self.old = f.make_user(telegram_id='777001', telegram_username='anna_run', first_name='Анна',
                               last_name='Петрова', phone='+79001234567')
        event = f.make_event()
        self.shift = f.make_shift(event)
        f.make_participation(self.old, self.shift, hours=5)
        register(self.client)
        self.new = User.objects.get(login='anna_web')

    def confirm(self, telegram_id='777001', username='anna_run'):
        token = issue_verify_token(self.new)
        return confirm_verify_token(token.token, telegram_id, username)

    def test_new_web_account_is_merged_into_old_profile(self):
        user, error = self.confirm()
        self.assertEqual(error, 'merged')
        self.assertEqual(user.pk, self.old.pk)
        self.assertFalse(User.objects.filter(pk=self.new.pk).exists())
        self.old.refresh_from_db()
        self.assertEqual(self.old.login, 'anna_web')
        self.assertTrue(self.old.check_password('Str0ng!pass'))
        self.assertTrue(self.old.telegram_verified)
        self.assertEqual(self.old.phone, '+79001234567')  # только что введённые данные свежее

    def test_history_stays_and_consent_moves(self):
        self.confirm()
        self.assertTrue(Participation.objects.filter(user=self.old, event_day=self.shift).exists())
        self.assertTrue(UserConsent.objects.filter(user=self.old, source='web_register').exists())

    def test_site_session_continues_under_old_account(self):
        self.confirm()
        response = self.client.get(reverse('settings'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.wsgi_request.user.pk, self.old.pk)

    def test_old_profile_found_by_username_gets_real_telegram_id(self):
        User.objects.filter(pk=self.old.pk).update(telegram_id='import:abc')
        user, error = self.confirm(telegram_id='555123')
        self.assertEqual(error, 'merged')
        self.old.refresh_from_db()
        self.assertEqual(self.old.telegram_id, '555123')

    def test_ambiguous_username_is_not_merged(self):
        User.objects.filter(pk=self.old.pk).update(telegram_id='import:abc')
        f.make_user(telegram_id='777002', telegram_username='ANNA_RUN')  # тот же ник у другого реального Telegram
        user, error = self.confirm(telegram_id='555123')
        self.assertNotEqual(error, 'merged')
        self.assertTrue(User.objects.filter(pk=self.new.pk).exists())

    def test_two_real_accounts_are_never_merged_automatically(self):
        User.objects.filter(pk=self.new.pk).update(telegram_id='888999')
        user, error = self.confirm()
        self.assertEqual(error, 'conflict')
        self.assertTrue(User.objects.filter(pk=self.new.pk).exists())
