"""Удаление аккаунта тех. админом — через архив на 30 дней в отдельной БД (2026-11-13).

Аккаунт со всеми его данными (участия, роли, достижения, комментарии…) исчезает из
основной базы и сохраняется в отдельной БД `archive`. В «Настройки → Удалённые аккаунты»
(только тех. админ) его можно вернуть целиком в течение 30 дней, потом — удаление навсегда."""
from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import User, Participation, UserComment, TeamLeader, Application, AccountArchive
from blog.services import account_archive
from . import factories as f
from .react_payloads import payload


@override_settings(ANALYTICS_ADMIN_TG_IDS=['900'])
class AccountArchiveTests(TestCase):
    databases = {'default', 'archive'}

    def setUp(self):
        self.admin = f.make_user(telegram_id='900')
        self.user = f.make_team_leader(telegram_id='555', first_name='Анна', last_name='Удаляемая', telegram_username='anna_del')
        event = f.make_event()
        self.shift = f.make_shift(event)
        self.app = f.make_application(event, user=self.user, status='approved', shifts=[self.shift])
        f.make_participation(self.user, self.shift, hours=5)
        UserComment.objects.create(target_user=self.user, author=self.admin, text='хороший волонтёр')
        self.user_pk = self.user.pk  # после удаления Django обнуляет pk у объекта

    def archive(self):
        return account_archive.archive_account(self.admin, self.user, 'дубль')

    def test_account_disappears_from_main_db(self):
        self.archive()
        self.assertFalse(User.objects.filter(pk=self.user_pk).exists())
        self.assertFalse(Participation.objects.filter(event_day=self.shift).exists())
        self.assertEqual(AccountArchive.objects.using('archive').count(), 1)

    def test_restore_brings_back_everything(self):
        record = self.archive()
        account_archive.restore_account(self.admin, record.pk)
        user = User.objects.get(pk=self.user_pk)
        self.assertEqual(user.telegram_username, 'anna_del')
        self.assertTrue(Participation.objects.filter(user=user, event_day=self.shift).exists())
        self.assertTrue(TeamLeader.objects.filter(user=user).exists())
        self.assertTrue(UserComment.objects.filter(target_user=user).exists())
        self.assertEqual(Application.objects.get(pk=self.app.pk).user_id, user.pk)  # связь восстановлена
        self.assertFalse(AccountArchive.objects.using('archive').exists())

    def test_purge_after_30_days(self):
        self.archive()
        self.assertEqual(account_archive.purge_expired(now=timezone.now() + timedelta(days=29)), 0)
        self.assertEqual(account_archive.purge_expired(now=timezone.now() + timedelta(days=31)), 1)
        self.assertFalse(AccountArchive.objects.using('archive').exists())

    def test_restore_refused_if_telegram_taken_meanwhile(self):
        from django.core.exceptions import ValidationError
        record = self.archive()
        f.make_user(telegram_id='555')
        with self.assertRaises(ValidationError):
            account_archive.restore_account(self.admin, record.pk)
        self.assertEqual(AccountArchive.objects.using('archive').count(), 1)  # архив цел

    def test_only_tech_admin(self):
        with self.assertRaises(PermissionDenied):
            account_archive.archive_account(f.make_manager(), self.user, 'x')

    def test_settings_page_lists_and_restores(self):
        record = self.archive()
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('settings')), reverse('account_archive'))
        row = payload(self, self.client.get(reverse('account_archive')))['rows'][0]
        self.assertIn('Удаляемая', row['name'])
        self.assertEqual(row['restore'], reverse('account_archive_restore', args=[record.pk]))
        self.client.post(reverse('account_archive_restore', args=[record.pk]))
        self.assertTrue(User.objects.filter(pk=self.user_pk).exists())

    def test_profile_delete_button_archives(self):
        self.client.force_login(self.admin)
        url = reverse('profile_admin_delete', args=[self.user_pk])
        self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        answer = self.client.session[f'captcha_profile_admin_delete_{self.user_pk}']
        self.client.post(url, {'captcha_answer': answer, 'reason': 'дубль'})
        self.assertFalse(User.objects.filter(pk=self.user_pk).exists())
        self.assertEqual(AccountArchive.objects.using('archive').count(), 1)
