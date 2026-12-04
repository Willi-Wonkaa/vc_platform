"""Роли v2: временный тимлид и штаб на день.

REQ-ROLE-001 — временный тимлид: назначен тимлидом на позицию, но без роли «тимлид».
  На своей позиции — полный функционал тимлида; за её пределами — права волонтёра
  (не видит чужие функции мероприятия). Себе и волонтёрам показывается как «Тим-лидер»,
  менеджерам и техадмину — «Тим-лидер (временный)».
REQ-ROLE-002 — штаб: менеджер назначает человека штабом на конкретный день мероприятия.
  В этот день штаб видит все позиции и набор мероприятия, сканирует QR (выдаёт обеды/значки),
  получает запросы чек-ина волонтёров; не обрабатывает заявки. В другие дни — права обычной роли.
"""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from blog.models import EventGroup
from blog.services import hq, roles
from blog.services.bot_checkin import checkin_recipients
from blog.services.qr_attendance import can_mark_shift, can_scan
from . import factories as f
from .react_payloads import payload


class TemporaryTeamLeaderTests(TestCase):
    """REQ-ROLE-001."""

    def setUp(self):
        self.group = EventGroup.objects.create(title="Забег")
        self.own = f.make_event(event_group=self.group)
        self.other = f.make_event(event_group=self.group)
        self.temp = f.make_user()
        f.assign_team_leader(self.own, self.temp)
        self.full = f.make_team_leader()
        f.assign_team_leader(self.own, self.full)

    def test_temp_has_full_rights_on_own_position_only(self):
        self.assertTrue(roles.can_process_applications(self.temp, self.own.id))
        self.assertFalse(roles.can_process_applications(self.temp, self.other.id))
        self.assertFalse(roles.can_view_event_staff_data(self.temp, self.other))
        self.assertTrue(roles.can_view_event_staff_data(self.full, self.other))  # полноценный — видит

    def test_temp_flag_and_labels(self):
        manager = f.make_manager()
        self.assertTrue(roles.is_temp_team_leader(self.temp))
        self.assertFalse(roles.is_temp_team_leader(self.full))
        self.assertEqual(roles.role_label(self.temp), "Тим-лидер")
        self.assertEqual(roles.role_label(self.temp, viewer=self.temp), "Тим-лидер")
        self.assertEqual(roles.role_label(self.temp, viewer=manager), "Тим-лидер (временный)")
        self.assertEqual(roles.role_label(self.full, viewer=manager), "Тим-лидер")

    def test_finished_event_ends_temp_status(self):
        self.own.event_status = "finished"
        self.own.save(update_fields=["event_status"])
        self.assertFalse(roles.is_temp_team_leader(self.temp))


class HeadquartersTests(TestCase):
    """REQ-ROLE-002."""

    def setUp(self):
        self.today = timezone.localdate()
        self.group = EventGroup.objects.create(title="Забег")
        self.pos = f.make_event(event_group=self.group)
        self.shift_today = f.make_shift(self.pos, days_from_now=0)
        self.shift_tomorrow = f.make_shift(self.pos, days_from_now=1)
        self.manager = f.make_manager()
        self.staff = f.make_user()
        hq.assign(self.group, self.today, self.staff, self.manager)

    def test_staff_rights_on_their_day(self):
        self.assertTrue(hq.is_hq(self.staff, self.group.id, self.today))
        self.assertTrue(roles.can_view_event_staff_data(self.staff, self.pos))
        self.assertTrue(can_scan(self.staff))
        self.assertTrue(can_mark_shift(self.staff, self.shift_today))
        self.assertFalse(roles.can_process_applications(self.staff, self.pos.id))

    def test_no_staff_rights_on_other_day(self):
        self.assertFalse(hq.is_hq(self.staff, self.group.id, self.today + timedelta(days=1)))
        self.assertFalse(can_mark_shift(self.staff, self.shift_tomorrow))

    def test_staff_receives_checkin_requests_of_that_day(self):
        self.assertIn(self.staff, checkin_recipients(self.shift_today))
        self.assertNotIn(self.staff, checkin_recipients(self.shift_tomorrow))

    def test_only_manager_assigns(self):
        from django.core.exceptions import PermissionDenied
        with self.assertRaises(PermissionDenied):
            hq.assign(self.group, self.today, f.make_user(), f.make_user())

    def test_revoke(self):
        hq.revoke(self.group, self.today, self.staff, self.manager)
        self.assertFalse(hq.is_hq(self.staff, self.group.id, self.today))


class TemporaryTeamLeaderUiTests(TestCase):
    """REQ-ROLE-001: менеджер видит «временный» и может сделать человека постоянным тимлидом."""

    def setUp(self):
        self.manager = f.make_manager()
        self.temp = f.make_user()
        f.assign_team_leader(f.make_event(), self.temp)

    def test_manager_sees_temp_mark_in_profile_and_list(self):
        from django.urls import reverse
        self.client.force_login(self.manager)
        self.assertContains(self.client.get(reverse("profile_detail", args=[self.temp.id])), "Тим-лидер (временный)")
        self.assertContains(self.client.get(reverse("user_list") + "?all=1"), "Тим-лидер (временный)")

    def test_temp_does_not_see_mark_about_self(self):
        from django.urls import reverse
        self.client.force_login(self.temp)
        self.assertNotContains(self.client.get(reverse("profile_detail", args=[self.temp.id])), "временный")

    def test_manager_promotes_to_full(self):
        from django.urls import reverse
        self.client.force_login(self.manager)
        self.client.post(reverse("profile_make_team_leader", args=[self.temp.id]))
        self.assertTrue(roles.is_team_leader(self.temp))
        self.assertFalse(roles.is_temp_team_leader(self.temp))

    def test_volunteer_cannot_promote(self):
        from django.urls import reverse
        self.client.force_login(f.make_user())
        r = self.client.post(reverse("profile_make_team_leader", args=[self.temp.id]))
        self.assertIn(r.status_code, (302, 403))
        self.assertFalse(roles.is_team_leader(self.temp))


class HeadquartersUiTests(TestCase):
    """REQ-ROLE-002: менеджер назначает и снимает штаб на странице мероприятия."""

    def setUp(self):
        from django.urls import reverse
        self.group = EventGroup.objects.create(title="Забег")
        self.shift = f.make_shift(f.make_event(event_group=self.group), days_from_now=2)
        self.manager, self.person = f.make_manager(), f.make_user()
        self.page = reverse("event_group_detail", args=[self.group.id])
        self.add = reverse("event_group_hq_add", args=[self.group.id])
        self.remove = reverse("event_group_hq_remove", args=[self.group.id])

    def test_manager_adds_and_removes(self):
        self.client.force_login(self.manager)
        day = self.shift.day.isoformat()
        self.client.post(self.add, {"day": day, "user": self.person.id})
        self.assertTrue(hq.is_hq(self.person, self.group.id, self.shift.day))
        self.assertContains(self.client.get(self.page), "Штаб по дням")
        self.client.post(self.remove, {"day": day, "user": self.person.id})
        self.assertFalse(hq.is_hq(self.person, self.group.id, self.shift.day))

    def test_volunteer_cannot_add(self):
        self.client.force_login(self.person)
        r = self.client.post(self.add, {"day": self.shift.day.isoformat(), "user": self.person.id})
        self.assertIn(r.status_code, (302, 403))
        self.assertFalse(hq.is_hq(self.person, self.group.id, self.shift.day))


class AssignTemporaryTeamLeaderTests(TestCase):
    """REQ-ROLE-003: в настройках («Тим-лидеры») менеджер назначает временного тимлида
    на конкретную позицию конкретного мероприятия."""

    def setUp(self):
        from django.urls import reverse
        self.url = reverse("settings_temp_team_lead")
        self.position = f.make_event(event_group=EventGroup.objects.create(title="Забег"))
        self.person = f.make_user()

    def test_manager_assigns_temp_team_leader_to_position(self):
        self.client.force_login(f.make_manager())
        self.client.post(self.url, {"position": self.position.id, "user": self.person.id})
        self.assertTrue(roles.is_team_leader_of_event(self.person, self.position.id))
        self.assertTrue(roles.is_temp_team_leader(self.person))
        self.assertFalse(roles.is_team_leader(self.person))

    def test_settings_page_shows_form(self):
        from django.urls import reverse
        self.client.force_login(f.make_manager())
        response = self.client.get(reverse('settings') + '?tab=team_leaders&partial=1')
        data = payload(self, response, 'runc-react-settings-team-leaders')
        self.assertEqual(data['temporaryUrl'], reverse('settings_temp_team_lead'))
        self.assertIn(self.position.pk, {pk for pk, _ in data['positions']})

    def test_volunteer_cannot_assign(self):
        self.client.force_login(self.person)
        self.client.post(self.url, {"position": self.position.id, "user": self.person.id})
        self.assertFalse(roles.is_team_leader_of_event(self.person, self.position.id))
