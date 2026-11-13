"""Сканеры не засоряют техбот (2026-11-13).

Боты перебирают /.env, /.git, /wp-login.php… — это гости, и сайт отвечает им 404. Такие
запросы не пишем в поток действий и не считаем «новым IP». Действия вошедших людей (даже
с 404) и обычные страницы гостей — пишем как раньше. За Cloudflare настоящий IP приходит
в CF-Connecting-IP."""
from django.test import TestCase
from django.urls import reverse

from blog.models import InteractionLog, OpsEvent
from blog.services.ops_events import client_ip
from . import factories as f


class ScannerNoiseTests(TestCase):
    def test_guest_404_probe_is_not_logged(self):
        for path in ('/.env', '/.env.uat', '/app/.env', '/wp-login.php', '/.git/config'):
            self.client.get(path, REMOTE_ADDR='104.196.202.45')
        self.assertFalse(InteractionLog.objects.exists())
        self.assertFalse(OpsEvent.objects.filter(kind='ip').exists())

    def test_guest_real_page_is_still_logged(self):
        self.client.get(reverse('login'), REMOTE_ADDR='10.0.0.3')
        self.assertTrue(InteractionLog.objects.filter(source='web').exists())

    def test_logged_in_user_404_is_still_logged(self):
        self.client.force_login(f.make_user())
        self.client.get('/no-such-page/', REMOTE_ADDR='10.0.0.4')
        self.assertTrue(InteractionLog.objects.filter(source='web').exists())

    def test_real_ip_behind_cloudflare(self):
        from django.test import RequestFactory
        request = RequestFactory().get('/', REMOTE_ADDR='172.68.1.1', HTTP_X_FORWARDED_FOR='172.68.1.1',
                                       HTTP_CF_CONNECTING_IP='203.0.113.9')
        self.assertEqual(client_ip(request), '203.0.113.9')
