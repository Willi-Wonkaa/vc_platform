"""REQ-ROLE-004 — «Штаб по функции»: участники функции HQ_FUNCTION и тимлиды таких позиций
становятся штабом мероприятия в дни своих смен (наравне с ручным назначением REQ-ROLE-002)."""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from blog.models import EventGroup
from blog.services import hq
from blog.services.bot_checkin import HQ_FUNCTION, checkin_recipients
from blog.services.position_pool import assign_function, function_category
from blog.services.qr_attendance import can_mark_shift, can_scan
from . import factories as f


class HqByFunctionTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.group = EventGroup.objects.create(title="Забег")
        self.hq_pos = f.make_event(event_group=self.group)
        assign_function(self.hq_pos, category=function_category(HQ_FUNCTION))
        self.hq_today = f.make_shift(self.hq_pos, days_from_now=0)
        self.hq_next = f.make_shift(self.hq_pos, days_from_now=1)
        self.plain = f.make_event(event_group=self.group)
        self.plain_today = f.make_shift(self.plain, days_from_now=0)
        self.plain_next = f.make_shift(self.plain, days_from_now=1)
        self.member = f.make_user(telegram_id=1001)
        f.make_participation(self.member, self.hq_today, status='pending')

    def test_member_is_hq_only_on_their_day_and_group(self):
        self.assertTrue(hq.is_hq(self.member, self.group.id, self.today))
        self.assertFalse(hq.is_hq(self.member, self.group.id, self.today + timedelta(days=1)))
        other = EventGroup.objects.create(title="Другое")
        self.assertFalse(hq.is_hq(self.member, other.id, self.today))
        self.assertTrue(hq.is_hq_today_anywhere(self.member))

    def test_member_scanner_rights(self):
        self.assertTrue(can_scan(self.member))
        self.assertTrue(can_mark_shift(self.member, self.plain_today))
        self.assertFalse(can_mark_shift(self.member, self.plain_next))

    def test_not_hq_without_participation(self):
        self.assertFalse(hq.is_hq(f.make_user(), self.group.id, self.today))
        plain_member = f.make_user()
        f.make_participation(plain_member, self.plain_today, status='pending')
        self.assertFalse(hq.is_hq(plain_member, self.group.id, self.today))

    def test_team_lead_of_function_position_is_hq_on_shift_days(self):
        tl = f.make_user()
        f.assign_team_leader(self.hq_pos, tl)
        self.assertTrue(hq.is_hq(tl, self.group.id, self.today))
        self.assertTrue(hq.is_hq(tl, self.group.id, self.today + timedelta(days=1)))
        self.assertFalse(hq.is_hq(tl, self.group.id, self.today + timedelta(days=2)))

    def test_team_lead_of_plain_position_is_not_hq(self):
        tl = f.make_user()
        f.assign_team_leader(self.plain, tl)
        self.assertFalse(hq.is_hq(tl, self.group.id, self.today))

    def test_recipients_have_no_duplicates(self):
        hq.assign(self.group, self.today, self.member, f.make_manager())
        users = hq.hq_users(self.group.id, self.today)
        self.assertEqual([u.pk for u in users].count(self.member.pk), 1)
        self.assertEqual([u.pk for u in checkin_recipients(self.plain_today)].count(self.member.pk), 1)

    def test_group_page_shows_by_function_mark(self):
        self.client.force_login(f.make_manager())
        r = self.client.get(reverse("event_group_detail", args=[self.group.id]))
        self.assertContains(r, self.member.full_name)
        self.assertContains(r, "по функции")
        row = next(d for d in r.context["hq_days"] if d["day"] == self.today)
        self.assertEqual(row["auto_users"], [self.member])
        self.assertEqual(row["users"], [])
