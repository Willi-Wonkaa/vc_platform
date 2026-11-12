"""Телефон: только российские мобильные (SIM) номера, хранение +7XXXXXXXXXX,
привычный вид +7 (900) 123-45-67 и маска ввода на формах."""
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from blog.services.phones import normalize_ru_phone, format_ru_phone
from . import factories as f


class RuPhoneServiceTests(SimpleTestCase):
    def test_accepts_usual_spellings(self):
        for raw in ('+7 (900) 123-45-67', '89001234567', '8 900 123 45 67', '79001234567',
                    '9001234567', '+7-900-123-45-67', ' +7 900 1234567 '):
            self.assertEqual(normalize_ru_phone(raw), '+79001234567', raw)

    def test_rejects_non_mobile_and_foreign_and_garbage(self):
        for raw in ('+7 495 123-45-67', '+380 50 123 4567', '12345', '+7 900 123-45-6', '+7 900 123-45-678', 'телефон'):
            with self.assertRaises(ValidationError, msg=raw):
                normalize_ru_phone(raw)

    def test_display_format(self):
        self.assertEqual(format_ru_phone('+79001234567'), '+7 (900) 123-45-67')
        self.assertEqual(format_ru_phone('8 900 123 45 67'), '+7 (900) 123-45-67')
        self.assertEqual(format_ru_phone('не номер'), 'не номер')  # старые данные не теряем


class PhoneFormsTests(TestCase):
    def register(self, phone):
        return self.client.post(reverse('register'), dict(
            last_name='Иванов', first_name='Иван', telegram_username='ivan_p', phone=phone,
            birthday='2000-01-01', login='ivan_phone', password='Str0ng!pass', password2='Str0ng!pass',
            pd_consent='on'))

    def test_registration_stores_normalized_phone(self):
        self.register('8 (900) 765-43-21')
        from blog.models import User
        self.assertEqual(User.objects.get(login='ivan_phone').phone, '+79007654321')

    def test_registration_rejects_invalid_phone(self):
        response = self.register('+7 495 000-00-00')
        self.assertContains(response, 'мобильный номер')
        from blog.models import User
        self.assertFalse(User.objects.filter(login='ivan_phone').exists())

    def test_registration_page_has_phone_mask(self):
        html = self.client.get(reverse('register')).content.decode()
        self.assertIn('data-phone-mask', html)
        self.assertIn('inputmode="tel"', html)

    def test_profile_form_shows_phone_in_usual_format(self):
        user = f.make_user(phone='+79001234567')
        self.client.force_login(user)
        html = self.client.get(reverse('profile_edit')).content.decode()
        self.assertIn('+7 (900) 123-45-67', html)
        self.assertIn('data-phone-mask', html)
