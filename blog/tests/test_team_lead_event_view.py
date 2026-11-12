"""Тим-лидер видит по мероприятию то же, что менеджер (кто где тим-лидер, набор, люди в
сменах), но работает только со своими функциями: чужие таблицы — только просмотр."""
from django.test import TestCase
from django.urls import reverse

from blog.models import EventGroup
from . import factories as f


class TeamLeadEventViewTests(TestCase):
    def setUp(self):
        self.group = EventGroup.objects.create(title='Кубок')
        self.mine = f.make_event(title='Выдача пакетов', event_group=self.group)
        self.other = f.make_event(title='Финиш', event_group=self.group)
        self.mine_shift, self.other_shift = f.make_shift(self.mine), f.make_shift(self.other)
        self.tl = f.make_team_leader(first_name='Олег', last_name='Свой')
        f.assign_team_leader(self.mine, self.tl)
        self.other_tl = f.make_team_leader(first_name='Ирина', last_name='Чужая')
        f.assign_team_leader(self.other, self.other_tl)
        self.volunteer = f.make_user(first_name='Пётр', last_name='Волонтёров')
        self.app = f.make_application(self.other, user=self.volunteer, status='new', shifts=[self.other_shift])
        self.client.force_login(self.tl)

    def test_event_page_shows_team_leads_and_recruitment(self):
        page = self.client.get(reverse('event_group_detail', args=[self.group.pk])).content.decode()
        self.assertIn('Чужая', page)  # кто тим-лидер соседней функции

    def test_other_function_volunteers_are_visible_read_only(self):
        page = self.client.get(reverse('event_detail', args=[self.other.pk])).content.decode()
        self.assertIn('Волонтёров', page)
        self.assertNotIn(reverse('application_shift_process', args=[self.app.pk, self.other_shift.pk]), page)

    def test_cannot_change_other_function(self):
        response = self.client.post(reverse('application_shift_process', args=[self.app.pk, self.other_shift.pk]), {'status': 'approved'})
        self.app.refresh_from_db()
        self.assertNotEqual(self.app.shift_decisions.get(shift=self.other_shift).status, 'approved')

    def test_plain_volunteer_sees_no_applications(self):
        self.client.force_login(f.make_user())
        page = self.client.get(reverse('event_detail', args=[self.other.pk])).content.decode()
        self.assertNotIn('Волонтёров', page)
