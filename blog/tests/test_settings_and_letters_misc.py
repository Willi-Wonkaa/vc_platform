"""Оставшиеся непокрытые маршруты хаба настроек и конструктора писем: const_edit
(двухшаговое подтверждение капчей), verify_telegram_start (deep-link в бота),
webapp_entry (лоадер Mini App), letter_font_delete, letter_template_delete.
"""
from django.test import TestCase, override_settings
from django.urls import reverse

from blog.models import Const, LetterFont, ThankYouLetterTemplate
from . import factories as f


class ConstEditTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.client.force_login(self.manager)
        self.const = Const.objects.create(name='late_cancel_hours', value=24)

    def test_unchanged_value_saves_without_captcha(self):
        r = self.client.post(reverse('const_edit', args=[self.const.id]), {'value': '24'})
        self.assertIn(r.status_code, (200, 302))
        self.const.refresh_from_db()
        self.assertEqual(self.const.value, 24)

    def test_changed_value_requires_captcha_first(self):
        r = self.client.post(reverse('const_edit', args=[self.const.id]), {'value': '48'})
        self.assertEqual(r.status_code, 200)
        self.const.refresh_from_db()
        self.assertEqual(self.const.value, 24, 'без капчи значение меняться не должно')

    def test_changed_value_with_correct_captcha_saves(self):
        session_key = f'captcha_const_{self.const.id}'
        session = self.client.session
        session[session_key] = 5
        session.save()
        r = self.client.post(reverse('const_edit', args=[self.const.id]), {
            'value': '48', 'captcha_answer': '5',
        })
        self.assertIn(r.status_code, (200, 302))
        self.const.refresh_from_db()
        self.assertEqual(self.const.value, 48)

@override_settings(TG_BOT_USERNAME='test_vc_bot')
class VerifyTelegramStartTests(TestCase):
    def test_authenticated_user_redirected_to_bot(self):
        user = f.make_user()
        self.client.force_login(user)
        r = self.client.post(reverse('verify_telegram_start'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('t.me/test_vc_bot', r['Location'])
        self.assertIn('verify_', r['Location'])

    def test_anonymous_redirected_to_login(self):
        r = self.client.post(reverse('verify_telegram_start'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login', r['Location'])

    def test_get_not_allowed(self):
        user = f.make_user()
        self.client.force_login(user)
        r = self.client.get(reverse('verify_telegram_start'))
        self.assertEqual(r.status_code, 405)


class WebappEntryTests(TestCase):
    def test_entry_allows_telegram_frame_via_csp(self):
        """REQ-BOT-005: /webapp/ — frame-ancestors Telegram, без X-Frame-Options."""
        r = self.client.get(reverse('webapp_entry'))
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Frame-Options', r)
        self.assertIn("frame-ancestors 'self' https://web.telegram.org https://*.telegram.org",
                      r['Content-Security-Policy'])
        self.assertContains(r, 'blog/js/webapp-entry')
        self.assertContains(r, 'telegram-web-app.js')

    def test_entry_repeat_login_ok(self):
        """REQ-BOT-005: повторный вход через Mini App проходит без ошибок."""
        from unittest import mock
        payload = {'user': {'id': 777, 'first_name': 'A'}}
        with mock.patch('blog.services.telegram_auth.validate_init_data', return_value=payload):
            for _ in range(2):
                r = self.client.post(reverse('webapp_auth'), {'init_data': 'x'})
                self.assertEqual(r.status_code, 200)
                self.assertIn('redirect', r.json())

    def test_whole_site_frames_inside_mini_app_only(self):
        """Mini App = полный сайт: в сессии Mini App любая страница открывается во фрейме
        Telegram Web/Desktop; обычная веб-сессия по-прежнему защищена DENY."""
        user = f.make_manager()
        self.client.force_login(user)
        for name in ('dashboard', 'user_list'):
            plain = self.client.get(reverse(name))
            self.assertEqual(plain['X-Frame-Options'], 'DENY')
            self.assertNotIn('Content-Security-Policy', plain)
        session = self.client.session
        session['is_webapp_session'] = True
        session.save()
        for name in ('dashboard', 'user_list'):
            response = self.client.get(reverse(name))
            self.assertNotIn('X-Frame-Options', response)
            self.assertIn("frame-ancestors 'self' https://web.telegram.org", response['Content-Security-Policy'])
            self.assertContains(response, 'blog/js/telegram-webapp')
            self.assertContains(response, 'data-webapp-session')

    def test_regular_site_has_no_telegram_sdk(self):
        self.client.force_login(f.make_manager())
        response = self.client.get(reverse('dashboard'))
        self.assertNotContains(response, 'telegram-web-app.js')

    def test_cookie_samesite_none_for_https_mini_app(self):
        from django.conf import settings
        self.assertIn(settings.SESSION_COOKIE_SAMESITE, ('Lax', 'None'))
        self.assertEqual(settings.CSRF_COOKIE_SAMESITE, settings.SESSION_COOKIE_SAMESITE)
        if settings.SESSION_COOKIE_SAMESITE == 'None':
            self.assertTrue(settings.SESSION_COOKIE_SECURE)


class LetterTemplateDeleteTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.client.force_login(self.manager)

    def test_delete_removes_template(self):
        tpl = ThankYouLetterTemplate.objects.create(title='Удаляемый')
        r = self.client.post(reverse('letter_template_delete', args=[tpl.id]))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(ThankYouLetterTemplate.objects.filter(id=tpl.id).exists())

    def test_forbidden_for_volunteer(self):
        tpl = ThankYouLetterTemplate.objects.create(title='Не тронь')
        volunteer = f.make_user()
        self.client.force_login(volunteer)
        r = self.client.post(reverse('letter_template_delete', args=[tpl.id]))
        self.assertEqual(r.status_code, 403)
        self.assertTrue(ThankYouLetterTemplate.objects.filter(id=tpl.id).exists())


class LetterFontDeleteTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.client.force_login(self.manager)

    def test_delete_custom_font(self):
        font = LetterFont.objects.create(name='Мой шрифт', font_file=b'fake', is_builtin=False)
        r = self.client.post(reverse('letter_font_delete', args=[font.id]))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(LetterFont.objects.filter(id=font.id).exists())

    def test_builtin_font_cannot_be_deleted(self):
        font = LetterFont.objects.create(name='Встроенный', font_file=b'fake', is_builtin=True)
        r = self.client.post(reverse('letter_font_delete', args=[font.id]))
        self.assertEqual(r.status_code, 302)
        self.assertTrue(LetterFont.objects.filter(id=font.id).exists())
