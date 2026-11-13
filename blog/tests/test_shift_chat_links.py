"""Чат на каждую смену (2026-11-13).

Как это работает в жизни: у функции несколько смен (суббота, воскресенье), у каждой
свой чат в Telegram. Ссылку на чат смены ставит менеджер или тим-лидер ЭТОЙ функции.
Волонтёр, которого одобрили на смену, получает в боте чат именно своей смены. Если у
смены своего чата нет — общий чат мероприятия (как было раньше). Если ссылку добавили
позже — её досылают уже одобренным на эту смену, ровно один раз.
"""
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from blog.models import ApplicationShiftDecision, BotOutbox
from blog.services import shift_chats
from blog.services.applications import process_application, process_shift_decision
from blog.services.notifications import send_pending_approval_links
from . import factories as f


class ShiftChatLinkTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.event = f.make_event(chat_link='https://t.me/event_chat')
        self.sat = f.make_shift(self.event, days_from_now=3)
        self.sun = f.make_shift(self.event, days_from_now=4)
        self.leader = f.make_team_leader()
        f.assign_team_leader(self.event, self.leader)
        self.volunteer = f.make_user()
        BotOutbox.objects.all().delete()

    def messages(self, user=None):
        user = user or self.volunteer
        return list(BotOutbox.objects.filter(chat_id=user.telegram_id).values_list('text', flat=True))

    def test_approval_sends_chat_of_that_shift(self):
        self.sat.chat_link = 'https://t.me/sat_chat'
        self.sat.save()
        app = f.make_application(self.event, user=self.volunteer, shifts=[self.sat, self.sun])

        process_shift_decision(app, self.sat, 'approved', processed_by=self.manager)

        [text] = self.messages()
        self.assertIn('https://t.me/sat_chat', text)
        self.assertNotIn('https://t.me/event_chat', text)
        decision = ApplicationShiftDecision.objects.get(application=app, shift=self.sat)
        self.assertIsNotNone(decision.chat_link_sent_at)

    def test_shift_without_own_chat_gets_event_chat(self):
        app = f.make_application(self.event, user=self.volunteer, shifts=[self.sun])
        process_shift_decision(app, self.sun, 'approved', processed_by=self.manager)
        self.assertIn('https://t.me/event_chat', self.messages()[0])

    def test_whole_application_approval_lists_chat_of_each_shift(self):
        self.sat.chat_link = 'https://t.me/sat_chat'
        self.sat.save()
        self.sun.chat_link = 'https://t.me/sun_chat'
        self.sun.save()
        app = f.make_application(self.event, user=self.volunteer, shifts=[self.sat, self.sun])

        process_application(app, 'approved', processed_by=self.manager)

        [text] = self.messages()
        self.assertIn('https://t.me/sat_chat', text)
        self.assertIn('https://t.me/sun_chat', text)
        self.assertIn(self.sat.day.strftime('%d.%m'), text)

    def test_team_leader_sets_chat_and_approved_get_it_once(self):
        approved = f.make_application(self.event, user=self.volunteer, shifts=[self.sat], status='approved')
        other_day = f.make_application(self.event, shifts=[self.sun], status='approved')
        waiting = f.make_application(self.event, shifts=[self.sat], status='new')

        sent = shift_chats.set_shift_chat_link(self.leader, self.sat, 'https://t.me/sat_chat')

        self.assertEqual(sent, 1)
        self.sat.refresh_from_db()
        self.assertEqual(self.sat.chat_link, 'https://t.me/sat_chat')
        self.assertIn('https://t.me/sat_chat', self.messages()[0])
        self.assertEqual(self.messages(other_day.user), [])
        self.assertEqual(self.messages(waiting.user), [])
        # Тот же адрес ещё раз — повторно не шлём.
        self.assertEqual(shift_chats.set_shift_chat_link(self.leader, self.sat, 'https://t.me/sat_chat'), 0)
        self.assertEqual(len(self.messages()), 1)
        self.assertTrue(approved.pk)

    def test_changed_chat_is_sent_again(self):
        f.make_application(self.event, user=self.volunteer, shifts=[self.sat], status='approved')
        shift_chats.set_shift_chat_link(self.manager, self.sat, 'https://t.me/old')
        shift_chats.set_shift_chat_link(self.manager, self.sat, 'https://t.me/new')
        texts = self.messages()
        self.assertEqual(len(texts), 2)
        self.assertIn('https://t.me/new', texts[1])

    def test_only_manager_or_leader_of_this_function(self):
        stranger = f.make_team_leader()
        f.assign_team_leader(f.make_event(), stranger)
        with self.assertRaises(PermissionDenied):
            shift_chats.set_shift_chat_link(stranger, self.sat, 'https://t.me/x')
        with self.assertRaises(PermissionDenied):
            shift_chats.set_shift_chat_link(self.volunteer, self.sat, 'https://t.me/x')

    def test_clearing_chat_is_allowed_and_sends_nothing(self):
        f.make_application(self.event, user=self.volunteer, shifts=[self.sat], status='approved')
        shift_chats.set_shift_chat_link(self.leader, self.sat, 'https://t.me/sat_chat')
        BotOutbox.objects.all().delete()
        self.assertEqual(shift_chats.set_shift_chat_link(self.leader, self.sat, ''), 0)
        self.sat.refresh_from_db()
        self.assertIsNone(self.sat.chat_link)
        self.assertEqual(self.messages(), [])

    def test_event_chat_resend_skips_shift_that_already_has_own_chat(self):
        """Менеджер поменял общий чат меро: досылаем только тем, кому чат ещё не уходил."""
        self.event.chat_link = None
        self.event.save()
        self.sat.chat_link = 'https://t.me/sat_chat'
        self.sat.save()
        app = f.make_application(self.event, user=self.volunteer, shifts=[self.sat])
        process_shift_decision(app, self.sat, 'approved', processed_by=self.manager)
        BotOutbox.objects.all().delete()

        self.event.chat_link = 'https://t.me/event_chat'
        self.event.save()
        self.assertEqual(send_pending_approval_links(self.event), 0)
        self.assertEqual(self.messages(), [])


class ShiftChatViewTests(TestCase):
    def setUp(self):
        self.event = f.make_event()
        self.shift = f.make_shift(self.event)
        self.leader = f.make_team_leader()
        f.assign_team_leader(self.event, self.leader)
        self.url = reverse('shift_chat_link', args=[self.event.id, self.shift.id])

    def test_team_leader_of_function_saves_link(self):
        self.client.force_login(self.leader)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.client.post(self.url, {'chat_link': 'https://t.me/sat_chat'})
        self.shift.refresh_from_db()
        self.assertEqual(self.shift.chat_link, 'https://t.me/sat_chat')

    def test_volunteer_cannot(self):
        self.client.force_login(f.make_user())
        self.assertEqual(self.client.post(self.url, {'chat_link': 'https://t.me/x'}).status_code, 403)

    def test_leader_sees_button_on_event_page(self):
        self.client.force_login(self.leader)
        html = self.client.get(reverse('event_detail', args=[self.event.id])).content.decode()
        self.assertIn(self.url, html)
