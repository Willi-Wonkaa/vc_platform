"""«Спец. возможности» техадмина и вход под пользователем (REQ-ADM-001, REQ-ADM-002)."""
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from blog.logging_utils import actor, get_web_logger
from blog.models import InteractionLog, OpsEvent
from . import factories as f
from .react_payloads import payload

TECH_ID = '900'


@override_settings(ANALYTICS_ADMIN_TG_IDS=[TECH_ID])
class TechSpecialBase(TestCase):
    def setUp(self):
        self.admin = f.make_user(telegram_id=TECH_ID)
        self.volunteer = f.make_user(first_name='Анна', last_name='Петрова')

    def start(self, target):
        return self.client.post(reverse('tech_impersonate_start'), {'user': target.pk})


class AccessTests(TechSpecialBase):
    def test_tech_admin_sees_page(self):
        """REQ-ADM-001: страница доступна техадмину."""
        self.client.force_login(self.admin)
        response = self.client.get(reverse('tech_special'))
        self.assertEqual(payload(self, response)['loginUrl'], reverse('tech_impersonate_start'))

    def test_others_forbidden(self):
        """REQ-ADM-001: менеджеру и волонтёру — 403, вход под пользователем недоступен."""
        for user in (f.make_manager(), self.volunteer):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse('tech_special')).status_code, 403)
            self.assertEqual(self.start(self.volunteer).status_code, 403)
            self.assertNotIn('impersonator_id', self.client.session)

    def test_start_requires_post(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('tech_impersonate_start')).status_code, 405)


class ImpersonationTests(TechSpecialBase):
    def test_start_switches_session_and_shows_banner(self):
        """REQ-ADM-001: сессия становится сессией человека, сверху плашка."""
        self.client.force_login(self.admin)
        response = self.start(self.volunteer)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session['impersonator_id'], self.admin.pk)
        page = self.client.get(reverse('settings'))
        self.assertEqual(page.wsgi_request.user.pk, self.volunteer.pk)
        self.assertContains(page, 'Вы вошли как')
        self.assertContains(page, 'Анна')
        self.assertContains(page, 'Вернуться в свой аккаунт')

    def test_no_banner_in_normal_session(self):
        self.client.force_login(self.admin)
        self.assertNotContains(self.client.get(reverse('tech_special')), 'Вы вошли как')

    def test_cannot_impersonate_self_or_tech_admin_or_blocked(self):
        """REQ-ADM-001: под собой, другим техадмином и заблокированным — нельзя."""
        other_admin = f.make_user(telegram_id='901')
        blocked = f.make_user(status='blacklisted')
        with override_settings(ANALYTICS_ADMIN_TG_IDS=[TECH_ID, '901']):
            self.client.force_login(self.admin)
            for target in (self.admin, other_admin, blocked):
                self.start(target)
                self.assertNotIn('impersonator_id', self.client.session)
                self.assertEqual(self.client.get(reverse('tech_special')).wsgi_request.user.pk, self.admin.pk)

    def test_unknown_user(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse('tech_impersonate_start'), {'user': 99999})
        self.assertRedirects(response, reverse('tech_special'), fetch_redirect_response=False)
        self.assertNotIn('impersonator_id', self.client.session)

    def test_stop_restores_admin(self):
        """REQ-ADM-001: «Вернуться» — снова техадмин, ведёт на tech_special, флага нет."""
        self.client.force_login(self.admin)
        self.start(self.volunteer)
        response = self.client.post(reverse('tech_impersonate_stop'))
        self.assertRedirects(response, reverse('tech_special'))
        self.assertNotIn('impersonator_id', self.client.session)
        self.assertEqual(self.client.get(reverse('tech_special')).wsgi_request.user.pk, self.admin.pk)

    def test_stop_without_impersonation_is_harmless(self):
        self.client.force_login(self.volunteer)
        response = self.client.post(reverse('tech_impersonate_stop'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get(reverse('settings')).wsgi_request.user.pk, self.volunteer.pk)

    def test_stop_when_no_longer_tech_admin_logs_out(self):
        self.client.force_login(self.admin)
        self.start(self.volunteer)
        with override_settings(ANALYTICS_ADMIN_TG_IDS=[]):
            self.client.post(reverse('tech_impersonate_stop'))
        self.assertFalse(self.client.get(reverse('settings')).wsgi_request.user.is_authenticated)

    def test_logout_clears_flag(self):
        """REQ-ADM-001: обычный выход тоже стирает флаг."""
        self.client.force_login(self.admin)
        self.start(self.volunteer)
        self.client.get(reverse('logout'))
        self.assertNotIn('impersonator_id', self.client.session)
        self.client.force_login(self.volunteer)
        self.assertNotContains(self.client.get(reverse('settings')), 'Вы вошли как')


class LoggingTests(TechSpecialBase):
    def test_start_and_stop_are_logged(self):
        """REQ-ADM-002: начало и конец — в vc.web и в ops-событиях."""
        self.client.force_login(self.admin)
        with self.assertLogs('vc.web', level='INFO') as logs:
            self.start(self.volunteer)
            self.client.post(reverse('tech_impersonate_stop'))
        text = '\n'.join(logs.output)
        self.assertIn('Вход под пользователем', text)
        self.assertIn('Возврат в свой аккаунт', text)
        texts = list(OpsEvent.objects.values_list('text', flat=True))
        self.assertTrue(any('Вход под пользователем' in t for t in texts))
        self.assertTrue(any('Возврат в свой аккаунт' in t for t in texts))

    def test_post_in_session_is_marked_in_logs(self):
        """REQ-ADM-002: POST-действие в сессии помечено в vc.web и в InteractionLog.detail."""
        logger = get_web_logger('test.impersonation')

        def fake_update(user, post):
            logger.info('действие %s', actor(user))

        self.client.force_login(self.admin)
        self.start(self.volunteer)
        with mock.patch('blog.services.appearance.update_appearance', side_effect=fake_update), \
                self.assertLogs('vc.web.test.impersonation', level='INFO') as logs:
            self.client.post(reverse('appearance_update'), {'x': '1'})
        self.assertIn(f'user={self.volunteer.pk}', logs.output[0])
        self.assertIn(f'[via admin={self.admin.pk}]', logs.output[0])
        row = InteractionLog.objects.filter(source='web', user=self.volunteer, action__startswith='POST').first()
        self.assertEqual(row.detail.get('impersonated_by'), self.admin.pk)

    def test_actor_not_marked_outside_session(self):
        self.client.force_login(self.volunteer)
        self.assertNotIn('via admin', actor(self.volunteer))
        self.client.post(reverse('appearance_update'), {'x': '1'})
        self.assertNotIn('via admin', actor(self.volunteer))
        row = InteractionLog.objects.filter(source='web', user=self.volunteer).first()
        self.assertNotIn('impersonated_by', row.detail)
