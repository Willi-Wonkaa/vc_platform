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
from .react_payloads import payload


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


@override_settings(ANALYTICS_ADMIN_TG_IDS=['900'])
class MergeKeepsSessionsTests(TestCase):
    """После объединения никто не вылетает: ни человек (сессии обоих аккаунтов переходят
    на оставшийся, даже если сменился пароль), ни тех. админ, объединивший свой дубль."""

    def setUp(self):
        self.admin = f.make_user(telegram_id='900')
        self.keep = f.make_team_leader(telegram_id='legacy:k', first_name='Анна')
        self.keep.set_password('old-pass-1'); self.keep.save()
        self.dup = f.make_user(telegram_id='legacy:d', first_name='Анна', login='anna_new')
        self.dup.set_password('new-pass-2'); self.dup.save()
        User.objects.filter(pk=self.dup.pk).update(last_login=timezone.now())

    def test_both_accounts_stay_logged_in_on_site(self):
        from django.test import Client
        keep_client, dup_client = Client(), Client()
        keep_client.force_login(self.keep)
        dup_client.force_login(User.objects.get(pk=self.dup.pk))
        target = admin_merge_accounts(self.admin, self.keep, self.dup)
        for client in (keep_client, dup_client):
            response = client.get(reverse('settings'))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.wsgi_request.user.pk, target.pk)

    def test_admin_merging_own_duplicate_stays_logged_in(self):
        own_dup = f.make_user(telegram_id='legacy:a2', first_name='Админ')
        self.client.force_login(self.admin)
        url = reverse('account_merge_admin')
        self.client.post(url, {'action': 'preview', 'first': self.admin.pk, 'second': own_dup.pk})
        answer = self.client.session['captcha_account_merge']
        self.client.post(url, {'action': 'merge', 'first': self.admin.pk, 'second': own_dup.pk, 'captcha_answer': answer})
        response = self.client.get(reverse('settings'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.wsgi_request.user.is_authenticated)


@override_settings(ANALYTICS_ADMIN_TG_IDS=['900'])
class MergePreviewFilterTests(TestCase):
    def test_preview_payload_marks_rows_that_can_be_hidden(self):
        admin = f.make_user(telegram_id='900')
        a = f.make_user(telegram_id='legacy:x', first_name='Иван', last_name='Иванов', phone='+79000000001', email='')
        b = f.make_user(telegram_id='legacy:y', first_name='Иван', last_name='Петров', phone='', email='i@x.ru')
        rows = {r['field']: r for r in merge_preview(a, b)['fields']}
        self.assertTrue(rows['first_name']['same'])     # одинаковые
        self.assertTrue(rows['phone']['same'])          # одно пустое
        self.assertFalse(rows['last_name']['same'])     # реальная разница
        self.client.force_login(admin)
        page = self.client.post(reverse('account_merge_admin'), {'action': 'preview', 'first': a.pk, 'second': b.pk})
        visible = {row['label']: row['same'] for row in payload(self, page)['preview']['rows']}
        self.assertTrue(visible['first_name'])
        self.assertTrue(visible['phone'])
        self.assertFalse(visible['last_name'])


@override_settings(ANALYTICS_ADMIN_TG_IDS=['900'])
class MergeNoDuplicatesTests(TestCase):
    """Оба аккаунта были в одном и том же (2026-11-13): после слияния у оставшегося — по
    одной записи. Иначе тим-лидер дважды в списке функций мероприятия, часы удваиваются."""

    def setUp(self):
        from blog.models import EventStaff
        self.admin = f.make_user(telegram_id='900')
        self.a = f.make_team_leader(telegram_id='111', first_name='Иван', last_name='Петров')
        self.b = f.make_team_leader(telegram_id='legacy:b', first_name='Иван', last_name='Петров')
        from blog.models import EventGroup
        self.event = f.make_event(event_group=EventGroup.objects.create(title='Кубок'))
        self.day1, self.day2 = f.make_shift(self.event, days_from_now=-3), f.make_shift(self.event, days_from_now=-2)
        for user in (self.a, self.b):
            EventStaff.objects.create(event=self.event, user=user, staff_role='team_lead')
        f.make_application(self.event, self.a, status='approved', shifts=[self.day1])
        f.make_application(self.event, self.b, status='approved', shifts=[self.day1, self.day2])
        f.make_participation(self.a, self.day1, status='pending', hours=0)
        f.make_participation(self.b, self.day1, hours=6)
        f.make_participation(self.b, self.day2, hours=5)

    def test_one_record_of_each_kind_remains(self):
        from blog.models import Application, ApplicationShiftDecision, EventStaff
        target = admin_merge_accounts(self.admin, self.b, self.a)
        self.assertEqual(EventStaff.objects.filter(event=self.event, user=target, staff_role='team_lead').count(), 1)
        self.assertEqual(TeamLeader.objects.filter(user=target, revoked_at__isnull=True).count(), 1)
        self.assertEqual(Application.objects.filter(event=self.event, user=target).count(), 1)
        app = Application.objects.get(event=self.event, user=target)
        self.assertEqual(set(ApplicationShiftDecision.objects.filter(application=app).values_list('shift_id', flat=True)),
                         {self.day1.pk, self.day2.pk})
        self.assertEqual(set(app.selected_shifts.values_list('pk', flat=True)), {self.day1.pk, self.day2.pk})
        day1 = Participation.objects.filter(user=target, event_day=self.day1)
        self.assertEqual([(p.status, float(p.hours)) for p in day1], [('attended', 6.0)])  # явка важнее «ожидается»
        target.refresh_from_db()
        self.assertEqual(float(target.total_hours), 11.0)

    def test_group_page_lists_team_lead_once(self):
        target = admin_merge_accounts(self.admin, self.b, self.a)
        group = self.event.event_group
        self.client.force_login(f.make_manager())
        page = self.client.get(reverse('event_group_detail', args=[group.pk]))
        self.assertEqual(page.status_code, 200)
        self.assertEqual(page.context['events'][0].team_leads_list, [target.full_name])
