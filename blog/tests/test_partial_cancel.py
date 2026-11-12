"""Отмена заявки по сменам: волонтёр отказывается от одной смены — остальные остаются
(раньше отмена снимала заявку целиком, со всеми сменами)."""
from django.test import TestCase
from django.urls import reverse

from blog.models import ApplicationShiftDecision, Participation
from blog.services.applications import cancel_application
from tg_bot import services
from . import factories as f


class PartialCancelTests(TestCase):
    def setUp(self):
        self.event = f.make_event()
        self.sat, self.sun = f.make_shift(self.event, days_from_now=5), f.make_shift(self.event, days_from_now=6)
        self.user = f.make_user()
        self.app = f.make_application(self.event, user=self.user, status='approved', shifts=[self.sat, self.sun])
        for shift in (self.sat, self.sun):
            f.make_participation(self.user, shift, status='pending', hours=0)

    def test_cancel_one_shift_keeps_the_other(self):
        cancel_application(self.app, 'заболел в субботу', shifts=[self.sat])
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, 'approved')
        self.assertEqual(list(self.app.selected_shifts.all()), [self.sun])
        self.assertFalse(ApplicationShiftDecision.objects.filter(application=self.app, shift=self.sat).exists())
        self.assertFalse(Participation.objects.filter(user=self.user, event_day=self.sat).exists())
        self.assertTrue(Participation.objects.filter(user=self.user, event_day=self.sun).exists())

    def test_cancel_all_shifts_cancels_application(self):
        cancel_application(self.app, 'не смогу', shifts=[self.sat, self.sun])
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, 'cancelled')

    def test_web_form_cancels_selected_shift(self):
        self.client.force_login(self.user)
        page = self.client.get(reverse('application_cancel', args=[self.app.pk]))
        self.assertContains(page, f'value="{self.sat.pk}"')
        self.client.post(reverse('application_cancel', args=[self.app.pk]), {'reason': 'дела', 'shifts': [self.sat.pk]})
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, 'approved')
        self.assertEqual(list(self.app.selected_shifts.all()), [self.sun])

    def test_bot_cancels_one_shift(self):
        _, error = services.cancel_own_application(self.user.id, self.app.id, 'дела', shift_ids=[self.sun.id])
        self.assertIsNone(error)
        self.app.refresh_from_db()
        self.assertEqual(list(self.app.selected_shifts.all()), [self.sat])
