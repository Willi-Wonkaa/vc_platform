"""React payload contract: same visibility, URLs and CSRF as Django fallback."""
import json
import re
from urllib.parse import parse_qs, urlsplit

from django.test import TestCase
from django.urls import reverse

from . import factories as f


class ReactPageTests(TestCase):
    def payload(self, response, script_id='runc-react-data'):
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        match = re.search(rf'<script id="{script_id}" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        self.assertIn('data-react-fallback', html)
        data = json.loads(match.group(1))
        self.assertEqual(data['schema'], 1)
        return data

    def test_public_experience_has_no_owner_controls_or_private_contact(self):
        user = f.make_user(email='private-contact@example.com')
        event = f.make_event(title='Волонтёрский забег')
        f.make_participation(user, f.make_shift(event, days_from_now=-2))
        data = self.payload(self.client.get(reverse('public_experience', args=[user.experience_token])))
        self.assertEqual(data['name'], user.full_name)
        self.assertEqual(data['experience']['total'], 1)
        self.assertEqual(data['experience']['rows'][0]['href'], reverse('event_detail', args=[event.pk]))
        self.assertFalse(data['experience']['addUrl'])
        self.assertNotIn('private-contact@example.com', str(data))

    def test_own_profile_payload_keeps_application_and_modal_links(self):
        user = f.make_user()
        event = f.make_event()
        f.make_application(event, user=user, shifts=[f.make_shift(event)], status='rejected')
        self.client.force_login(user)
        data = self.payload(self.client.get(reverse('profile_detail', args=[user.pk])))
        self.assertEqual(data['applications'][0]['statusLabel'], 'Резерв')
        self.assertEqual(data['applications'][0]['href'], reverse('event_detail', args=[event.pk]))
        self.assertEqual(data['qrUrl'], reverse('personal_qr'))
        self.assertEqual(data['experience']['addUrl'], reverse('external_experience_add'))
        self.assertTrue(data['experience']['csrfToken'])

    def test_pending_application_keeps_server_actions_and_permissions(self):
        volunteer = f.make_user()
        event = f.make_event()
        application = f.make_application(event, user=volunteer, shifts=[f.make_shift(event)])
        url = reverse('pending_applications') + '?source=menu'
        self.client.force_login(volunteer)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(f.make_manager())
        data = self.payload(self.client.get(url))
        self.assertEqual(data['pendingCount'], 1)
        self.assertEqual(data['rows'][0]['processUrl'], reverse('application_process', args=[application.pk]))
        self.assertEqual(data['next'], url)
        self.assertTrue(data['csrfToken'])

    def test_location_form_reuses_django_validation_and_ajax_partial(self):
        url = reverse('location_create')
        self.client.force_login(f.make_manager())
        response = self.client.post(url, {'name': ''})
        data = self.payload(response)
        name = next(field for field in data['fields'] if field['name'] == 'name')
        self.assertTrue(name['errors'])
        self.assertTrue(data['csrfToken'])
        ajax = self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertContains(ajax, 'data-modal-form')
        self.assertContains(ajax, 'data-react-page="modal-form"')
        self.assertNotContains(ajax, '<body')

    def test_import_form_preserves_fixed_position_and_multipart_post(self):
        event = f.make_event()
        url = reverse('import_preview') + f'?event={event.pk}'
        self.client.force_login(f.make_manager())
        data = self.payload(self.client.get(url))
        self.assertEqual(data['action'], url)
        self.assertEqual(data['fixedEvent']['id'], event.pk)
        self.assertEqual(data['enctype'], 'multipart/form-data')
        self.assertIn('type="file"', data['fields'][0]['widgetHtml'])

    def test_qr_scanner_only_exposes_grant_controls_to_manager(self):
        url = reverse('qr_scanner')
        self.client.force_login(f.make_user())
        self.assertEqual(self.client.get(url).status_code, 403)
        leader = f.make_team_leader()
        self.client.force_login(leader)
        data = self.payload(self.client.get(url))
        self.assertEqual(data['operatorId'], leader.pk)
        self.assertIsNone(data['grants'])
        self.assertNotIn('token', data)
        self.client.force_login(f.make_manager())
        manager_data = self.payload(self.client.get(url))
        self.assertEqual(manager_data['grants']['addUrl'], reverse('qr_scanner_grant'))
        self.assertTrue(manager_data['csrfToken'])

    def test_location_reference_panel_preserves_manager_ajax_contract(self):
        location = f.make_location('Новая площадка')
        url = reverse('location_list')
        self.client.force_login(f.make_user())
        self.assertEqual(self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest').status_code, 403)
        self.client.force_login(f.make_manager())
        self.assertRedirects(self.client.get(url), reverse('settings') + '?tab=locations')
        data = self.payload(self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest'))
        row = next(item for item in data['rows'] if item['id'] == location.pk)
        self.assertEqual(row['name'], location.name)
        self.assertEqual(row['editUrl'], reverse('location_edit', args=[location.pk]))

    def test_position_shift_payload_omits_staff_contacts_and_actions_for_volunteer(self):
        event = f.make_event()
        shift = f.make_shift(event, chat_link='https://t.me/staff-only-chat')
        url = reverse('event_detail', args=[event.pk])
        self.client.force_login(f.make_user())
        response = self.client.get(url)
        self.assertNotContains(response, 'https://t.me/staff-only-chat')
        data = self.payload(response, 'runc-react-position-shifts')
        self.assertIsNone(data['rows'][0]['staff'])
        self.assertFalse(data['rows'][0]['editUrl'])
        self.client.force_login(f.make_manager())
        row = self.payload(self.client.get(url), 'runc-react-position-shifts')['rows'][0]
        self.assertEqual(row['staff']['chatUrl'], shift.chat_link)
        self.assertEqual(row['editUrl'], reverse('event_shift_edit', args=[event.pk, shift.pk]))
        self.assertFalse(row['deleteUrl'])

    def test_recruitment_keeps_actions_per_shift_and_hides_rows_from_volunteer(self):
        position = f.make_event()
        shift = f.make_shift(position)
        volunteer = f.make_user()
        application = f.make_application(position, user=volunteer, shifts=[shift], status='approved')
        attendance = f.make_participation(volunteer, shift, status='pending')
        path = reverse('event_detail', args=[position.pk])
        self.client.force_login(volunteer)
        self.assertNotContains(self.client.get(path), 'runc-react-position-recruitment')
        self.client.force_login(f.make_manager())
        data = self.payload(self.client.get(path), 'runc-react-position-recruitment')
        entry = data['shifts'][0]
        row = entry['rows'][0]
        self.assertEqual(entry['id'], shift.pk)
        self.assertEqual(row['decisionUrl'], reverse('application_shift_process', args=[application.pk, shift.pk]))
        self.assertEqual(row['attendance']['id'], attendance.pk)

    def test_other_profiles_do_not_expose_private_profile_fields_to_volunteers(self):
        target = f.make_user(email='private-address@example.com', motivation='private-motivation')
        url = reverse('profile_detail', args=[target.pk])
        self.client.force_login(f.make_user())
        payload = self.payload(self.client.get(url))
        self.assertEqual(payload['name'], target.full_name)
        self.assertIsNone(payload['info'])
        self.assertIsNone(payload['questionnaire'])
        self.assertNotIn('private-address@example.com', str(payload))
        self.client.force_login(f.make_manager())
        payload = self.payload(self.client.get(url))
        self.assertIn('private-address@example.com', str(payload['info']))
        self.assertIn('private-motivation', str(payload['questionnaire']))
        self.assertIsNone(payload['technicalActions'])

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
