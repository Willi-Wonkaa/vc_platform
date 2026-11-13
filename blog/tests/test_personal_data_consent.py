"""Согласие на обработку ПД: обязательная галочка при веб-регистрации и уведомление
в /start бота. Согласия хранятся отдельной таблицей, связь — по id пользователя."""
from django.test import TestCase
from django.urls import reverse

from blog.models import User, UserConsent
from blog.services import consents
from tg_bot.templates_loader import render
from . import factories as f

POLICY_URL = 'https://disk.360.yandex.ru/i/JjXluF8uSMht0w'


class WebRegistrationConsentTests(TestCase):
    def form(self, **extra):
        data = dict(last_name='Иванов', first_name='Иван', telegram_username='ivan',
                    phone='+79001112233', birthday='2000-01-01', login='ivan_web',
                    password='Str0ng!pass', password2='Str0ng!pass')
        data.update(extra)
        return data

    def test_page_shows_required_checkbox_with_policy_link(self):
        html = self.client.get(reverse('register')).content.decode()
        self.assertIn('name="pd_consent"', html)
        self.assertIn(POLICY_URL, html)

    def test_registration_without_checkbox_is_refused(self):
        self.client.post(reverse('register'), self.form())
        self.assertFalse(User.objects.filter(login='ivan_web').exists())

    def test_registration_with_checkbox_stores_consent(self):
        self.client.post(reverse('register'), self.form(pd_consent='on'))
        user = User.objects.get(login='ivan_web')
        consent = UserConsent.objects.get(user=user)
        self.assertEqual(consent.source, 'web_register')
        self.assertEqual(consent.document_url, POLICY_URL)


class BotConsentTests(TestCase):
    def test_start_message_mentions_consent_and_policy(self):
        text = render('common/start_new')
        self.assertIn('персональных данных', text)
        self.assertIn(POLICY_URL, text)

    def test_bot_consent_recorded_once(self):
        user = f.make_user()
        consents.record_pd_consent(user, 'bot_start')
        consents.record_pd_consent(user, 'bot_start')
        self.assertEqual(UserConsent.objects.filter(user=user).count(), 1)
