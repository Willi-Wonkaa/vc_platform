"""ID Добро.ру в профиле (2026-11-13): необязательное; можно отметить «Добро.ру нет».
Подсказка, где взять ID: на dobro.ru в профиле, вкладка «Личная книжка волонтёра»."""
from django.test import TestCase
from django.urls import reverse

from blog.forms import ProfileForm
from blog.services.profile_completion import profile_completion
from . import factories as f

BASE = {'first_name': 'Иван', 'telegram_username': 'ivan', 'phone': '+79001112233',
        'preferred_contact_methods': ['telegram']}


class DobroIdTests(TestCase):
    def form(self, **extra):
        return ProfileForm(data={**BASE, **extra}, instance=f.make_user())

    def test_id_is_optional_and_saved_without_spaces(self):
        self.assertTrue(self.form().is_valid())
        form = self.form(dobro_ru_id=' 12 345 678 ')
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().dobro_ru_id, '12345678')

    def test_id_is_digits_only(self):
        self.assertIn('dobro_ru_id', self.form(dobro_ru_id='abc').errors)

    def test_no_dobro_account(self):
        user = self.form(dobro_ru_absent='on').save()
        self.assertTrue(user.dobro_ru_absent)
        self.assertEqual(user.dobro_ru_id, '')

    def test_id_and_no_account_together_is_an_error(self):
        self.assertIn('dobro_ru_id', self.form(dobro_ru_id='123', dobro_ru_absent='on').errors)

    def test_no_account_counts_as_answered(self):
        self.assertEqual(profile_completion({'dobro_ru_absent': True})['filled'], 1)
        self.assertEqual(profile_completion({'dobro_ru_id': '123'})['filled'], 1)
        self.assertEqual(profile_completion({'dobro_ru_absent': False})['filled'], 0)

    def test_edit_page_explains_where_to_find_id(self):
        self.client.force_login(f.make_user())
        html = self.client.get(reverse('profile_edit')).content.decode()
        self.assertIn('Личная книжка волонтёра', html)
        self.assertIn('name="dobro_ru_absent"', html)
