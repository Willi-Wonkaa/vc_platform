"""Проверки ссылок оболочки, доступных через серверные права."""

import json
import re
from urllib.parse import parse_qs, urlsplit

from django.test import TestCase
from django.urls import reverse

from . import factories as f


class ReactNavigationTests(TestCase):
    def navigation(self, response):
        self.assertEqual(response.status_code, 200)
        match = re.search(
            r'<script id="runc-react-navigation" type="application/json">(.*?)</script>',
            response.content.decode(), re.S,
        )
        self.assertIsNotNone(match)
        return json.loads(match[1])

    def test_guest_login_retains_return_path(self):
        data = self.navigation(self.client.get(reverse('dashboard') + '?ref=welcome'))
        login = urlsplit(data['loginUrl'])
        self.assertEqual(login.path, reverse('login'))
        self.assertEqual(parse_qs(login.query), {'next': ['/?ref=welcome']})
        self.assertNotIn('account', data)

    def test_sidebar_and_mobile_items_follow_server_permissions(self):
        for account, mobile_slot, management in (
            (f.make_user(), 'profile', False),
            (f.make_team_leader(), 'profile', False),
            (f.make_manager(), 'applications', True),
        ):
            with self.subTest(slot=mobile_slot, user=account.pk):
                self.client.force_login(account)
                data = self.navigation(self.client.get(reverse('event_list')))
                self.assertEqual(data['account']['url'], reverse('profile_detail', args=[account.pk]))
                self.assertNotIn('email', data['account'])
                self.assertEqual(data['tabs'][-1]['tab'], mobile_slot)
                urls = {item['url'] for group in data['sidebar'] for item in group['links']}
                self.assertEqual(reverse('user_list') in urls, management)
                self.assertEqual(reverse('report_period') in urls, management)
                self.assertTrue(next(item for item in data['tabs'] if item['tab'] == 'events')['active'])
