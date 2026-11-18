"""Бот ходит в Telegram через прокси из TG_PROXY (хостер блокирует api.telegram.org)."""
from asgiref.sync import async_to_sync
from django.test import SimpleTestCase, override_settings

from tg_bot.bot import create_bot


class BotProxyTests(SimpleTestCase):
    def _session_proxy(self, bot):
        proxy = bot.session.proxy
        async_to_sync(bot.session.close)()
        return proxy

    @override_settings(TG_BOT_TOKEN='123456:TEST', TG_PROXY='socks5://127.0.0.1:10808')
    def test_proxy_from_settings_is_used(self):
        self.assertEqual(self._session_proxy(create_bot()), 'socks5://127.0.0.1:10808')

    @override_settings(TG_BOT_TOKEN='123456:TEST', TG_PROXY='')
    def test_without_proxy_bot_connects_directly(self):
        self.assertIsNone(self._session_proxy(create_bot()))

    @override_settings(TG_BOT_TOKEN='123456:TEST', TG_PROXY='socks5://127.0.0.1:10808')
    def test_proxy_session_detects_dead_tunnel_quickly(self):
        bot = create_bot()
        timeout = bot.session.timeout
        async_to_sync(bot.session.close)()
        self.assertLessEqual(timeout, 20)  # 1edcad8: таймаут прокси увеличен до 20 с

    @override_settings(TG_BOT_TOKEN='123456:TEST', TG_PROXY='socks5://127.0.0.1:10808')
    def test_proxy_connections_are_not_kept_alive(self):
        """VPN-узел молча рвёт соединения, живущие несколько минут; бот не должен
        держать одно соединение — каждый запрос идёт по свежему."""
        bot = create_bot()
        init = bot.session._connector_init
        async_to_sync(bot.session.close)()
        self.assertTrue(init.get('force_close'))

    @override_settings(TG_BOT_TOKEN='123456:TEST', TG_PROXY='', TG_API_URL='https://tg.example.workers.dev')
    def test_custom_api_url_routes_requests_through_worker(self):
        bot = create_bot()
        url = bot.session.api.api_url(token='123456:TEST', method='getMe')
        async_to_sync(bot.session.close)()
        self.assertEqual(url, 'https://tg.example.workers.dev/bot123456:TEST/getMe')

    @override_settings(TG_BOT_TOKEN='123456:TEST', TG_PROXY='', TG_API_URL='https://tg.example.workers.dev')
    def test_worker_session_recovers_from_stuck_connection_quickly(self):
        bot = create_bot()
        timeout, init = bot.session.timeout, bot.session._connector_init
        async_to_sync(bot.session.close)()
        self.assertLessEqual(timeout, 15)  # 1edcad8: таймаут воркера увеличен до 15 с
        self.assertTrue(init.get('force_close'))
