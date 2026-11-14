"""Пересекающиеся смены разных функций (решение 2026-11-13).

Подать заявки на пересекающиеся по времени смены можно, но работать — только на одной:
когда человека одобряют на одну, пересекающиеся заявки автоматически уходят в резерв.
Если потом его с той смены убирают в резерв (или он отказывается), автоматически
отправленные в резерв возвращаются в «на рассмотрении» — кроме тех, которые тим-лидер
перевёл в резерв сам. Тим-лидер видит пометку о других заявках на это же время."""
from datetime import datetime, timedelta

from django.test import TestCase
from django.utils import timezone

from blog.models import ApplicationShiftDecision as D
from blog.services import applications as app_service
from blog.services.shift_overlaps import overlapping_decisions, overlap_notes
from . import factories as f


def at(day_offset, hour):
    base = timezone.make_aware(datetime.combine(timezone.localdate() + timedelta(days=day_offset), datetime.min.time()))
    return base + timedelta(hours=hour)


class ShiftOverlapTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.user = f.make_user()
        self.finish = f.make_event(title='Финиш')
        self.start = f.make_event(title='Старт')
        self.other_day_event = f.make_event(title='Регистрация')
        self.s_finish = f.make_shift(self.finish, day=at(5, 0).date(), start_time=at(5, 8), end_time=at(5, 14))
        self.s_start = f.make_shift(self.start, day=at(5, 0).date(), start_time=at(5, 12), end_time=at(5, 18))
        self.s_other = f.make_shift(self.other_day_event, day=at(6, 0).date(), start_time=at(6, 8), end_time=at(6, 14))
        self.a_finish = f.make_application(self.finish, user=self.user, status='new', shifts=[self.s_finish])
        self.a_start = f.make_application(self.start, user=self.user, status='new', shifts=[self.s_start])
        self.a_other = f.make_application(self.other_day_event, user=self.user, status='new', shifts=[self.s_other])

    def decision(self, app, shift):
        return D.objects.get(application=app, shift=shift)

    def test_finds_only_time_overlaps(self):
        found = overlapping_decisions(self.decision(self.a_finish, self.s_finish))
        self.assertEqual([d.shift_id for d in found], [self.s_start.pk])

    def test_approval_sends_overlapping_to_reserve(self):
        app_service.process_shift_decision(self.a_finish, self.s_finish, 'approved', self.manager)
        start = self.decision(self.a_start, self.s_start)
        self.assertEqual(start.status, 'rejected')
        self.assertEqual(start.auto_reserved_by_id, self.decision(self.a_finish, self.s_finish).pk)
        self.assertEqual(self.decision(self.a_other, self.s_other).status, 'new')  # другой день не трогаем

    def test_reserving_approved_shift_brings_others_back(self):
        app_service.process_shift_decision(self.a_finish, self.s_finish, 'approved', self.manager)
        app_service.process_shift_decision(self.a_finish, self.s_finish, 'rejected', self.manager)
        start = self.decision(self.a_start, self.s_start)
        self.assertEqual(start.status, 'new')
        self.assertIsNone(start.auto_reserved_by_id)

    def test_manual_reserve_is_not_undone(self):
        app_service.process_shift_decision(self.a_finish, self.s_finish, 'approved', self.manager)
        app_service.process_shift_decision(self.a_start, self.s_start, 'rejected', self.manager)  # ТЛ сам
        app_service.process_shift_decision(self.a_finish, self.s_finish, 'rejected', self.manager)
        self.assertEqual(self.decision(self.a_start, self.s_start).status, 'rejected')

    def test_volunteer_cancel_brings_others_back(self):
        app_service.process_shift_decision(self.a_finish, self.s_finish, 'approved', self.manager)
        app_service.cancel_application(self.a_finish, 'передумал')
        self.assertEqual(self.decision(self.a_start, self.s_start).status, 'new')

    def test_team_lead_note(self):
        notes = overlap_notes([self.decision(self.a_finish, self.s_finish)])
        note = notes[self.decision(self.a_finish, self.s_finish).pk]
        self.assertIn('Старт', note)


class TeamLeadSeesOverlapTests(TestCase):
    def test_note_in_recruitment_table(self):
        manager = f.make_manager()
        user = f.make_user(first_name='Пётр')
        finish, start = f.make_event(title='Финиш'), f.make_event(title='Старт')
        s1 = f.make_shift(finish, day=at(5, 0).date(), start_time=at(5, 8), end_time=at(5, 14))
        s2 = f.make_shift(start, day=at(5, 0).date(), start_time=at(5, 12), end_time=at(5, 18))
        f.make_application(finish, user=user, status='new', shifts=[s1])
        f.make_application(start, user=user, status='new', shifts=[s2])
        self.client.force_login(manager)
        from django.urls import reverse
        import re
        html = self.client.get(reverse('event_detail', args=[finish.pk])).content.decode()
        # Только значок: список других смен — во всплывающей подсказке, не текстом в строке.
        icon = re.search(r'<span[^>]*class="overlap-icon"[^>]*>', html)
        self.assertIsNotNone(icon)
        self.assertIn('Также подал(а) на это время', icon.group(0))
        self.assertIn('Старт', icon.group(0))
        visible = re.sub(r'<[^>]+>', '', html)
        self.assertNotIn('Также подал(а) на это время', visible)

    def test_age_next_to_name_in_recruitment_table(self):
        import datetime
        from django.urls import reverse
        from django.utils import timezone
        manager = f.make_manager()
        today = timezone.localdate()
        user = f.make_user(first_name='Пётр', birthday=today.replace(year=today.year - 30))
        event = f.make_event(title='Финиш')
        shift = f.make_shift(event)
        f.make_application(event, user=user, status='new', shifts=[shift])
        self.client.force_login(manager)
        self.assertContains(self.client.get(reverse('event_detail', args=[event.pk])),
                            '<span class="volunteer-age" title="Возраст">30</span>', html=False)


class TeamLeadSeesOtherApplicationsTests(TestCase):
    def test_team_lead_sees_volunteer_other_positions(self):
        from django.urls import reverse
        mine, other = f.make_event(title='Выдача пакетов'), f.make_event(title='Пункт освежения')
        s1, s2 = f.make_shift(mine), f.make_shift(other, days_from_now=4)
        tl = f.make_team_leader()
        f.assign_team_leader(mine, tl)
        volunteer = f.make_user()
        f.make_application(mine, user=volunteer, status='new', shifts=[s1])
        f.make_application(other, user=volunteer, status='approved', shifts=[s2])
        self.client.force_login(tl)
        page = self.client.get(reverse('profile_detail', args=[volunteer.pk])).content.decode()
        self.assertIn('Заявки на смены', page)
        self.assertIn('Пункт освежения', page)
        self.assertIn('принят(а)', page)
