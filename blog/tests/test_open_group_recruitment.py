"""«Открыть набор на всё мероприятие»: одна кнопка публикует все функции и открывает
набор на все будущие смены — не нужно прокликивать каждую смену."""
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from blog.models import EventGroup
from blog.services.event_recruitment import open_group_recruitment
from . import factories as f


class OpenGroupRecruitmentTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Кубок')
        self.a = f.make_event(event_group=self.group, published=False)
        self.b = f.make_event(event_group=self.group, published=False)
        self.s1 = f.make_shift(self.a, recruit_status='closed')
        self.s2 = f.make_shift(self.b, days_from_now=4, recruit_status='closed')
        self.past = f.make_shift(self.b, days_from_now=-3, recruit_status='closed')
        self.full = f.make_shift(self.a, days_from_now=5, volunteer_needed=1, recruit_status='closed')
        f.make_application(self.a, status='approved', shifts=[self.full])

    def test_publishes_functions_and_opens_future_shifts(self):
        open_group_recruitment(self.manager, self.group)
        for obj in (self.a, self.b, self.s1, self.s2, self.past, self.full):
            obj.refresh_from_db()
        self.assertTrue(self.a.published_at and self.b.published_at)
        self.assertEqual((self.s1.recruit_status, self.s2.recruit_status), ('open', 'open'))
        self.assertEqual(self.past.recruit_status, 'closed')
        self.assertEqual(self.full.recruit_status, 'closed')  # уже укомплектована

    def test_only_manager(self):
        with self.assertRaises(PermissionDenied):
            open_group_recruitment(f.make_user(), self.group)

    def test_button_on_event_page(self):
        self.client.force_login(self.manager)
        url = reverse('event_group_open_recruitment', args=[self.group.pk])
        self.assertContains(self.client.get(reverse('event_group_detail', args=[self.group.pk])), url)
        self.client.post(url)
        self.s1.refresh_from_db()
        self.assertEqual(self.s1.recruit_status, 'open')
