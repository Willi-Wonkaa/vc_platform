"""React payload contract: same visibility, URLs and CSRF as Django fallback."""
import json
import re
from urllib.parse import parse_qs, urlsplit

from django.test import TestCase
from django.urls import reverse

from . import factories as f


class ReactPageTests(TestCase):
    def payload(self, response):
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        match = re.search(r'<script id="runc-react-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        self.assertIn('data-react-fallback', html)
        data = json.loads(match.group(1))
        self.assertEqual(data['schema'], 1)
        return data

    def test_guest_payload_only_contains_published_events(self):
        visible = f.make_event(title='Публичное </script><script>')
        f.make_shift(visible)
        hidden = f.make_event(title='Черновик', published=False)
        f.make_shift(hidden)
        data = self.payload(self.client.get(reverse('dashboard')))
        self.assertTrue(data['landing'])
        self.assertEqual([row['title'] for row in data['events']], [visible.title])
        self.assertNotIn('Черновик', str(data))

    def test_public_detail_preserves_login_next_and_modal(self):
        event = f.make_event()
        f.make_shift(event)
        url = reverse('public_event_detail', args=[event.public_token])
        apply = reverse('application_create') + f'?event={event.pk}'
        guest = self.payload(self.client.get(url))
        self.assertEqual(parse_qs(urlsplit(guest['apply']['url']).query)['next'], [apply])
        self.assertFalse(guest['apply']['modalTitle'])
        self.client.force_login(f.make_user())
        member = self.payload(self.client.get(url))
        self.assertEqual(member['apply']['url'], apply)
        self.assertTrue(member['apply']['modalTitle'])

    def test_dashboard_role_payload_has_no_manager_actions_for_volunteer(self):
        self.client.force_login(f.make_user())
        volunteer = self.payload(self.client.get(reverse('dashboard')))
        self.assertFalse(volunteer['manager'])
        self.assertEqual(len(volunteer['stats']), 3)
        self.assertEqual(len(volunteer['actions']), 2)
        self.assertEqual(volunteer['incidents'], [])
        self.assertEqual(volunteer['csrfToken'], '')
        self.client.force_login(f.make_manager())
        manager = self.payload(self.client.get(reverse('dashboard')))
        self.assertTrue(manager['manager'])
        self.assertEqual(len(manager['stats']), 5)
        self.assertIn(reverse('pending_applications'), [action['url'] for action in manager['actions']])
        self.assertTrue(manager['csrfToken'])

    def test_login_payload_keeps_next_and_never_renders_password(self):
        target = reverse('event_list')
        url = reverse('login') + '?next=' + target
        data = self.payload(self.client.post(url, {'login': 'nonexistent', 'password': 'never-in-html-987'}))
        self.assertEqual(data['next'], target)
        self.assertEqual(parse_qs(urlsplit(data['registerUrl']).query)['next'], [target])
        self.assertEqual([field['name'] for field in data['fields']], ['login', 'password'])
        self.assertNotIn('never-in-html-987', str(data))
        self.assertTrue(data['csrfToken'])

    def test_registration_payload_preserves_widgets_and_errors(self):
        response = self.client.post(reverse('register'), {
            'last_name': 'Тест', 'password': 'never-render-123', 'password2': 'different-987',
        })
        data = self.payload(response)
        fields = {field['name']: field for field in data['fields']}
        self.assertIn('data-datepicker', fields['birthday']['widgetHtml'])
        self.assertIn('data-phone-mask', fields['phone']['widgetHtml'])
        self.assertTrue(fields['first_name']['errors'])
        self.assertFalse(data['consent'])
        self.assertTrue(data['consentErrors'])
        self.assertNotIn('never-render-123', str(data))
        self.assertNotIn('different-987', str(data))

    def test_achievement_payload_preserves_server_groups(self):
        from blog.templatetags.react_profile import achievements
        user = f.make_user()
        data = achievements({
            'target': user, 'is_owner': True, 'earned_count': 0, 'total_count': 1,
            'achievement_groups': [{'group': 'Тест', 'items': [{
                'title': 'Первый старт', 'step_label': '', 'icon': '🏅',
                'description': 'Условие', 'tier_class': 'tier-test',
                'tier_name': 'Уровень', 'earned': False, 'earned_at': None,
                'holders_percent': 0, 'holders_count': 0,
            }]}],
        })
        self.assertEqual(data['profileUrl'], reverse('profile_detail', args=[user.pk]))
        self.assertEqual(data['groups'][0]['items'][0]['percent'], 0)
        self.assertFalse(data['groups'][0]['items'][0]['earned'])
