"""REQ-EVT-002 (закрыть набор на всё мероприятие) и REQ-EVT-003 (закрыть всё мероприятие)."""
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from blog.models import EventGroup
from blog.services.event_recruitment import close_group_recruitment, group_has_open_recruitment
from . import factories as f
from .react_payloads import payload


class CloseGroupRecruitmentTests(TestCase):
    """REQ-EVT-002."""

    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Кубок')
        self.a = f.make_event(event_group=self.group)
        self.b = f.make_event(event_group=self.group)
        self.s1 = f.make_shift(self.a)
        self.s2 = f.make_shift(self.b, days_from_now=5)
        self.detail = reverse('event_group_detail', args=[self.group.pk])
        self.close_url = reverse('event_group_close_recruitment', args=[self.group.pk])
        self.open_url = reverse('event_group_open_recruitment', args=[self.group.pk])

    def test_button_switches_with_open_recruitment(self):
        self.client.force_login(self.manager)
        page = self.client.get(self.detail)
        self.assertContains(page, self.close_url)
        self.assertNotContains(page, self.open_url)
        self.client.post(self.close_url)
        page = self.client.get(self.detail)
        self.assertContains(page, self.open_url)
        self.assertNotContains(page, self.close_url)

    def test_closes_all_open_future_shifts_of_all_positions(self):
        result = close_group_recruitment(self.manager, self.group)
        self.assertEqual(result['closed'], 2)
        for s in (self.s1, self.s2):
            s.refresh_from_db()
            self.assertEqual(s.recruit_status, 'closed')
        self.assertFalse(group_has_open_recruitment(self.group))

    def test_only_manager(self):
        with self.assertRaises(PermissionDenied):
            close_group_recruitment(f.make_user(), self.group)
        for user in (f.make_team_leader(), f.make_user()):
            self.client.force_login(user)
            self.assertEqual(self.client.post(self.close_url).status_code, 403)
        self.s1.refresh_from_db()
        self.assertEqual(self.s1.recruit_status, 'open')


class CloseGroupTests(TestCase):
    """REQ-EVT-003."""

    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Кубок')
        self.ready = f.make_event(event_group=self.group, title='Готовая')
        f.make_shift(self.ready, days_from_now=-3)
        self.no_number = f.make_event(event_group=self.group, title='Без числа')
        f.make_shift(self.no_number, days_from_now=-3)
        self.not_ready = f.make_event(event_group=self.group, title='Будущая')
        f.make_shift(self.not_ready, days_from_now=4)
        self.url = reverse('event_group_close', args=[self.group.pk])
        self.client.force_login(self.manager)

    def _post(self, **extra):
        data = {f'people_helped_{self.ready.pk}': '7', f'people_helped_{self.not_ready.pk}': '3'}
        data.update(extra)
        return self.client.post(self.url, data, follow=True)

    def test_button_and_screen(self):
        page = self.client.get(reverse('event_group_detail', args=[self.group.pk]))
        self.assertContains(page, self.url)
        data = payload(self, self.client.get(self.url))
        self.assertEqual({row['title'] for row in data['rows']},
                         {event.title for event in (self.ready, self.no_number, self.not_ready)})

    def test_prefills_people_helped(self):
        self.ready.people_helped = 11
        self.ready.save()
        data = payload(self, self.client.get(self.url))
        self.assertEqual(next(row['peopleHelped'] for row in data['rows'] if row['id'] == self.ready.pk), 11)

    def test_finishes_ready_skips_others(self):
        response = self._post()
        for e in (self.ready, self.no_number, self.not_ready):
            e.refresh_from_db()
        self.assertEqual((self.ready.event_status, self.ready.people_helped), ('finished', 7))
        self.assertNotEqual(self.no_number.event_status, 'finished')
        self.assertNotEqual(self.not_ready.event_status, 'finished')
        text = ' '.join(str(m) for m in response.context['messages'])
        self.assertIn('Завершено позиций: 1', text)
        self.assertIn('Пропущено: 2', text)

    def test_uses_saved_people_helped(self):
        self.no_number.people_helped = 5
        self.no_number.save()
        self._post()
        self.no_number.refresh_from_db()
        self.assertEqual(self.no_number.event_status, 'finished')

    def test_grants_achievements_like_event_close(self):
        from unittest import mock
        volunteer = f.make_user()
        shift = self.ready.shifts.first()
        f.make_participation(volunteer, shift, status='attended')
        with mock.patch('blog.services.achievements.grant_event_participants') as grant, \
                mock.patch('blog.services.achievements.recalc_user_achievements') as recalc:
            self._post()
        grant.assert_called_once()
        recalc.assert_called_once_with(volunteer)

    def test_only_manager(self):
        for user in (f.make_team_leader(), f.make_user()):
            self.client.force_login(user)
            self.assertEqual(self.client.get(self.url).status_code, 403)
            self.assertEqual(self.client.post(self.url, {f'people_helped_{self.ready.pk}': '7'}).status_code, 403)
        self.ready.refresh_from_db()
        self.assertNotEqual(self.ready.event_status, 'finished')

    def test_event_close_still_works(self):
        url = reverse('event_close', args=[self.ready.pk])
        self.client.post(url, {'people_helped': '9'})
        self.ready.refresh_from_db()
        self.assertEqual((self.ready.event_status, self.ready.people_helped), ('finished', 9))
        screen = self.client.get(reverse('event_close', args=[self.no_number.pk]))
        self.assertTrue(payload(self, screen)['row']['checklist']['ready'])
