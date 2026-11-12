"""Резерв: волонтёру не пишем автоматически (звучало как «ты нам не нужен»).
Сообщение уходит только по решению тим-лидера/менеджера кнопкой «Сообщить резерву»,
мягким текстом и один раз."""
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from blog.models import BotOutbox
from blog.services import applications as app_service
from blog.services.notifications import notify_reserve
from . import factories as f


class ReserveNoticeTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.event = f.make_event(title='Выдача пакетов')
        self.shift = f.make_shift(self.event)
        self.tl = f.make_team_leader()
        f.assign_team_leader(self.event, self.tl)
        self.volunteer = f.make_user(telegram_id='700100')
        self.application = f.make_application(self.event, user=self.volunteer, status='new', shifts=[self.shift])

    def outbox(self):
        return list(BotOutbox.objects.filter(chat_id='700100').values_list('text', flat=True))

    def test_moving_to_reserve_sends_nothing(self):
        app_service.process_shift_decision(self.application, self.shift, 'rejected', self.manager)
        self.assertEqual(self.outbox(), [])

    def test_approval_still_notifies(self):
        app_service.process_shift_decision(self.application, self.shift, 'approved', self.manager)
        self.assertTrue(any('одобрена' in t for t in self.outbox()))

    def test_team_lead_sends_soft_reserve_notice_once(self):
        app_service.process_shift_decision(self.application, self.shift, 'rejected', self.manager)
        self.assertEqual(notify_reserve(self.tl, self.shift), 1)
        self.assertEqual(notify_reserve(self.tl, self.shift), 0)
        [text] = self.outbox()
        self.assertIn('листе ожидания', text)
        self.assertNotIn('резерв</b>', text)

    def test_outsider_cannot_send(self):
        with self.assertRaises(PermissionDenied):
            notify_reserve(f.make_user(), self.shift)

    def test_button_on_function_page(self):
        app_service.process_shift_decision(self.application, self.shift, 'rejected', self.manager)
        self.client.force_login(self.tl)
        page = self.client.get(reverse('event_detail', args=[self.event.pk]))
        self.assertContains(page, reverse('shift_reserve_notify', args=[self.shift.pk]))
        self.client.post(reverse('shift_reserve_notify', args=[self.shift.pk]))
        self.assertEqual(len(self.outbox()), 1)
