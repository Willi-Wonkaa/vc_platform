"""Тех. админ объединяет два аккаунта одного человека (2026-11-13).

Остаётся профиль с максимальными правами (иначе — где больше истории); всё, чего в нём
нет, переносится из второго (смены, заявки, достижения, комментарии, роли), второй
удаляется. Различающиеся данные анкеты берутся из более свежего аккаунта (по последнему
входу / созданию)."""
from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import User, Participation, UserComment, TeamLeader
from blog.services.account_merge import admin_merge_accounts, merge_preview
from . import factories as f


@override_settings(ANALYTICS_ADMIN_TG_IDS=['900'])
class AdminMergeTests(TestCase):
    def setUp(self):
        self.admin = f.make_user(telegram_id='900')
        self.old = f.make_user(telegram_id='legacy:a', telegram_username='zhuravlev', first_name='Даниил',
                               last_name='Журавлев', phone='+79000000001', email='')
        self.old.created_at = timezone.now() - timedelta(days=300)
        User.objects.filter(pk=self.old.pk).update(created_at=self.old.created_at)
        self.new = f.make_team_leader(telegram_id='777', telegram_username='dicobrazd', first_name='Даниил',
                                      last_name='Журавлев', middle_name='Андреевич', phone='+79261432805',
                                      email='d@example.com')
        User.objects.filter(pk=self.new.pk).update(last_login=timezone.now())
        self.shift_old, self.shift_new = f.make_shift(f.make_event()), f.make_shift(f.make_event(), days_from_now=5)
        f.make_participation(self.old, self.shift_old, hours=6)
        f.make_participation(self.new, self.shift_new, hours=4)
        UserComment.objects.create(target_user=self.old, author=self.admin, text='работал на финише')

    def test_target_is_account_with_more_rights(self):
        target = admin_merge_accounts(self.admin, self.old, self.new)
        self.assertEqual(target.pk, self.new.pk)  # тим-лидер
        self.assertFalse(User.objects.filter(pk=self.old.pk).exists())

    def test_everything_moves_to_target(self):
        target = admin_merge_accounts(self.admin, self.old, self.new)
        self.assertEqual(Participation.objects.filter(user=target).count(), 2)
        self.assertTrue(UserComment.objects.filter(target_user=target, text='работал на финише').exists())
        self.assertTrue(TeamLeader.objects.filter(user=target).exists())
        target.refresh_from_db()
        self.assertEqual(float(target.total_hours), 10.0)

    def test_fresher_data_wins_and_empty_fields_are_filled(self):
        User.objects.filter(pk=self.new.pk).update(email='')
        User.objects.filter(pk=self.old.pk).update(email='old@example.com')
        target = admin_merge_accounts(self.admin, self.old, self.new)
        target.refresh_from_db()
        self.assertEqual(target.phone, '+79261432805')        # различаются — свежее (new)
        self.assertEqual(target.email, 'old@example.com')     # пусто в основном — из второго
        self.assertEqual(target.middle_name, 'Андреевич')

    def test_preview_shows_choices(self):
        preview = merge_preview(self.old, self.new)
        self.assertEqual(preview['target'].pk, self.new.pk)
        phone = next(r for r in preview['fields'] if r['field'] == 'phone')
        self.assertEqual(phone['result'], '+79261432805')

    def test_only_tech_admin(self):
        with self.assertRaises(PermissionDenied):
            admin_merge_accounts(f.make_manager(), self.old, self.new)

    def test_page_merges_after_captcha(self):
        self.client.force_login(self.admin)
        url = reverse('account_merge_admin')
        page = self.client.post(url, {'action': 'preview', 'first': self.old.pk, 'second': self.new.pk})
        self.assertContains(page, 'dicobrazd')
        answer = self.client.session['captcha_account_merge']
        self.client.post(url, {'action': 'merge', 'first': self.old.pk, 'second': self.new.pk, 'captcha_answer': answer})
        self.assertFalse(User.objects.filter(pk=self.old.pk).exists())
