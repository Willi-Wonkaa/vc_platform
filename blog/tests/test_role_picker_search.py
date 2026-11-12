"""Выбор людей при назначении ролей: поиск по Telegram-username и телефону, подпись
«Фамилия И. 67-67, kl-kl» — чтобы различать тёзок."""
from django.test import TestCase
from django.urls import reverse

from blog.services.user_table import picker_label
from . import factories as f


class RolePickerSearchTests(TestCase):
    def setUp(self):
        self.client.force_login(f.make_manager())
        self.target = f.make_user(first_name='Иван', last_name='Киркоров', phone='+79001236767', telegram_username='klubnika_kl')
        f.make_user(first_name='Иван', last_name='Киркоров', phone='+79005550000', telegram_username='other')

    def search(self, q):
        data = self.client.get(reverse('users_picker_data'), {'q': q, 'filter': 'not_team_lead'}).json()
        return [u['id'] for u in data['users']]

    def test_label_format(self):
        self.assertEqual(picker_label(self.target), 'Киркоров И. 67-67, kl-kl')

    def test_search_by_telegram_username(self):
        self.assertEqual(self.search('@klubnika'), [self.target.pk])

    def test_search_by_phone_digits(self):
        self.assertEqual(self.search('6767'), [self.target.pk])
        self.assertEqual(self.search('8 900 123-67-67'), [self.target.pk])

    def test_label_in_picker_response(self):
        data = self.client.get(reverse('users_picker_data'), {'q': 'klubnika'}).json()
        self.assertEqual(data['users'][0]['label'], 'Киркоров И. 67-67, kl-kl')
