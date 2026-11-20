"""Тестовый стенд (2026-11-20): при STAND_NAME в .env на всех страницах плашка «это не прод»,
на проде (STAND_NAME пуст) её нет."""
from django.test import TestCase, override_settings
from django.urls import reverse


class StandBannerTests(TestCase):
    @override_settings(STAND_NAME='Тестовый стенд')
    def test_banner_on_stand(self):
        page = self.client.get(reverse('login')).content.decode()
        self.assertIn('class="stand-banner"', page)
        self.assertIn('Тестовый стенд', page)

    @override_settings(STAND_NAME='')
    def test_no_banner_on_prod(self):
        self.assertNotIn('class="stand-banner"', self.client.get(reverse('login')).content.decode())
