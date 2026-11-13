"""IP-адреса тех, кто ходит на сайт (2026-11-13).

Как это должно работать: по каждому веб-запросу запоминаем IP — для вошедшего
человека и для гостя. Таблица web_client_ips: пара «IP + человек», когда впервые и
когда последний раз, сколько запросов. Новая пара — сообщение в техбот (тема «Новые IP»),
повторные запросы с того же IP — тишина. IP виден в потоке действий и в карточке человека.
"""
from django.test import TestCase
from django.urls import reverse

from blog.models import InteractionLog, OpsEvent, WebClientIP
from blog.services import ops_bot as svc
from . import factories as f


class WebClientIPTests(TestCase):
    def setUp(self):
        self.user = f.make_user(telegram_username='ivan', first_name='Иван', last_name='Петров')

    def get(self, ip, **headers):
        return self.client.get(reverse('event_list'), REMOTE_ADDR=ip, HTTP_USER_AGENT='TestBrowser/1', **headers)

    def test_ip_of_logged_in_user_is_stored_and_counted(self):
        self.client.force_login(self.user)
        self.get('10.0.0.1')
        self.get('10.0.0.1')
        row = WebClientIP.objects.get(user=self.user)
        self.assertEqual((row.ip, row.requests), ('10.0.0.1', 2))
        self.assertEqual(row.user_agent, 'TestBrowser/1')

    def test_new_ip_is_reported_to_ops_bot_once(self):
        self.client.force_login(self.user)
        self.get('10.0.0.1')
        self.get('10.0.0.1')
        [event] = OpsEvent.objects.filter(kind='ip')
        self.assertIn('10.0.0.1', event.text)
        self.assertIn('Иван Петров', event.text)
        self.get('10.0.0.2')
        self.assertEqual(OpsEvent.objects.filter(kind='ip').count(), 2)

    def test_guest_ip_is_stored_too(self):
        self.get('10.0.0.7')
        row = WebClientIP.objects.get(ip='10.0.0.7')
        self.assertIsNone(row.user)
        self.assertIn('гость', OpsEvent.objects.get(kind='ip').text)

    def test_ip_behind_proxy_is_taken_from_forwarded_header(self):
        self.client.force_login(self.user)
        self.get('127.0.0.1', HTTP_X_FORWARDED_FOR='203.0.113.5, 10.0.0.1')
        self.assertTrue(WebClientIP.objects.filter(user=self.user, ip='203.0.113.5').exists())

    def test_heartbeat_requests_are_not_counted(self):
        self.client.post('/analytics/ping/', REMOTE_ADDR='10.0.0.9')
        self.assertFalse(WebClientIP.objects.exists())

    def test_user_card_and_activity_show_ip(self):
        self.client.force_login(self.user)
        self.get('10.0.0.1')
        self.assertIn('10.0.0.1', svc.user_card(self.user))
        [line] = svc.activity_lines(list(InteractionLog.objects.filter(source='web')))
        self.assertIn('10.0.0.1', line)

    def test_ip_topic_can_be_switched_off(self):
        from blog.models import OPS_TOPICS
        self.assertIn('ip', dict(OPS_TOPICS))
