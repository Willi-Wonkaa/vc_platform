"""Вход после регистрации (баг 2026-11-13, прод).

Как было: человек регистрируется на сайте, вводит логин и пароль, сайт видит, что его
Telegram уже есть в базе, и ведёт в бота — тот присылает ссылку входа в старый профиль.
Логин и пароль из формы при этом выбрасывались: выйдя с сайта, человек вводил их и
получал «Неверный логин или пароль».

Как должно быть: введённые логин и пароль ждут подтверждения Telegram. Человек жмёт
«Старт» в боте по ссылке с сайта — со СВОЕГО Telegram — и логин/пароль ставятся на его
профиль. Чужой Telegram их применить не может (иначе можно было бы сменить пароль
чужому аккаунту). Плюс на сайте можно входить по @нику и почте, а аккаунту без пароля
сайт объясняет, как войти, вместо «неверный пароль».
"""
import re

from django.test import TestCase, override_settings
from django.urls import reverse

from blog.models import User
from blog.services import web_credentials
from . import factories as f

FORM = dict(last_name='Петров', first_name='Иван', telegram_username='@Ivan_Run', phone='+79001112233',
            birthday='2000-01-01', login='ivan_new', password='Str0ng!pass', password2='Str0ng!pass',
            pd_consent='on')


@override_settings(TG_BOT_USERNAME='runc_vc_bot')
class CredentialsSurviveKnownTelegramTests(TestCase):
    def setUp(self):
        self.old = f.make_user(telegram_id='777001', telegram_username='ivan_run')
        self.old.set_unusable_password()
        self.old.save()

    def register(self):
        response = self.client.post(reverse('register'), FORM)
        match = re.search(r'start=weblogin_([A-Za-z0-9_-]+)', response.content.decode())
        self.assertIsNotNone(match, 'в ссылке на бота нет токена')
        return match.group(1)

    def login(self, identifier, password='Str0ng!pass'):
        return self.client.post(reverse('login'), {'login': identifier, 'password': password})

    def test_credentials_are_applied_after_start_in_bot_and_login_works(self):
        token = self.register()
        self.assertFalse(User.objects.filter(login='ivan_new').exists())

        user, error = web_credentials.apply(token, '777001', 'Ivan_Run')

        self.assertIsNone(error)
        self.assertEqual(user.pk, self.old.pk)
        self.client.logout()
        response = self.login('ivan_new')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session['_auth_user_id']), self.old.pk)

    def test_other_telegram_cannot_apply(self):
        token = self.register()
        user, error = web_credentials.apply(token, '888002', 'someone_else')
        self.assertEqual(error, 'other_user')
        self.old.refresh_from_db()
        self.assertFalse(self.old.has_usable_password())

    def test_token_works_once(self):
        token = self.register()
        web_credentials.apply(token, '777001', 'ivan_run')
        self.assertEqual(web_credentials.apply(token, '777001', 'ivan_run')[1], 'invalid')

    def test_login_taken_meanwhile(self):
        token = self.register()
        f.make_user(login='ivan_new')
        self.assertEqual(web_credentials.apply(token, '777001', 'ivan_run')[1], 'login_taken')


class FlexibleLoginTests(TestCase):
    def setUp(self):
        self.user = f.make_user(telegram_username='Kate_Run', email='kate@example.com', login='kate')
        self.user.set_password('Str0ng!pass')
        self.user.save()

    def login(self, identifier, password='Str0ng!pass'):
        return self.client.post(reverse('login'), {'login': identifier, 'password': password}, follow=True)

    def test_login_by_nick_or_email(self):
        for identifier in ('@kate_run', 'kate_run', 'KATE@example.com', 'kate'):
            self.client.logout()
            self.login(identifier)
            self.assertEqual(int(self.client.session.get('_auth_user_id', 0)), self.user.pk, identifier)

    def test_wrong_password_is_still_wrong(self):
        response = self.login('@kate_run', 'nope-nope-1')
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, 'Неверный логин или пароль')

    def test_account_without_password_gets_a_hint(self):
        bot_only = f.make_user(telegram_username='bot_only', email='bot@example.com')
        bot_only.set_unusable_password()
        bot_only.save()
        response = self.login('bot@example.com', 'whatever-1')
        self.assertContains(response, '/webaccess')
        self.assertNotContains(response, 'Неверный логин или пароль')
