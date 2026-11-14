"""Отметка через бота (на случай, когда сайт лежит, а бот работает).

Волонтёр подходит к тим-лидеру или в штаб, называет фамилию и жмёт в боте «Отметиться»:
первый запрос за смену — «пришёл», второй — «пообедал», третий — «ухожу». Подтверждает
тим-лидер позиции или волонтёр штаба этого дня. Перекличка — ТЛ отмечает список сам.
"""
import datetime
from unittest import mock

from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.utils import timezone

from blog.models import EventGroup, Participation, ShiftAttendance, ShiftMeal
from blog.services import bot_checkin as ci
from blog.services.position_pool import assign_function, function_category
from . import factories as f

HQ = 'Реализация волонтёрской программы и организация работы волонтёров'


def at(hours):
    """Сегодня, HH:00 по Москве."""
    day = timezone.localdate()
    return timezone.make_aware(datetime.datetime.combine(day, datetime.time(0))) + datetime.timedelta(hours=hours)


def now_is(moment):
    return mock.patch('blog.services.bot_checkin.timezone.now', return_value=moment)


class CheckinBase(TestCase):
    def setUp(self):
        self.group = EventGroup.objects.create(title='Московский марафон')
        self.position = f.make_event(title='Волонтёр выдачи', event_group=self.group)
        self.shift = f.make_shift(self.position, day=timezone.localdate(), start_time=at(10), end_time=at(16))
        self.volunteer = f.make_user(last_name='Иванова', first_name='Мария', tshirt_size='M', telegram_id=111)
        f.make_application(self.position, user=self.volunteer, status='approved', shifts=[self.shift])
        self.part = f.make_participation(self.volunteer, self.shift, status='pending', hours=0)
        self.leader = f.make_team_leader(telegram_id=222)
        f.assign_team_leader(self.position, self.leader)
        hq_position = f.make_event(title='Штаб', event_group=self.group)
        assign_function(hq_position, category=function_category(HQ))
        hq_shift = f.make_shift(hq_position, day=timezone.localdate(), start_time=at(7), end_time=at(20))
        self.hq = f.make_user(telegram_id=333)
        f.make_participation(self.hq, hq_shift, status='pending', hours=0)


class CheckinWindowTests(CheckinBase):
    def test_too_early_tells_when_it_opens(self):
        with now_is(at(9)):
            target = ci.checkin_target(self.volunteer)
        self.assertEqual(target['error'], 'too_early')
        self.assertEqual(target['opens_at'], at(10) - datetime.timedelta(minutes=30))

    def test_opens_30_minutes_before_and_lasts_till_end(self):
        for moment in (at(9.5), at(15.9)):
            with now_is(moment):
                self.assertEqual(ci.checkin_target(self.volunteer)['kind'], 'arrival')
        with now_is(at(16.5)):
            self.assertEqual(ci.checkin_target(self.volunteer)['error'], 'no_shift')


class CheckinRequestTests(CheckinBase):
    def request(self, moment=None):
        with now_is(moment or at(10)):
            return ci.request_checkin(self.volunteer)

    def test_recipients_are_team_lead_and_hq_of_that_day(self):
        result = self.request()
        self.assertEqual(result['request'].kind, 'arrival')
        self.assertEqual({u.pk for u in result['recipients']}, {self.leader.pk, self.hq.pk})
        self.assertEqual(result['card']['tshirt'], 'M')
        self.assertIn('Волонтёр выдачи', result['card']['position'])

    def test_hq_can_mute_requests(self):
        ci.set_muted(self.hq, True)
        self.assertEqual({u.pk for u in self.request()['recipients']}, {self.leader.pk})

    def test_second_request_while_pending_is_refused(self):
        self.request()
        self.assertEqual(self.request()['error'], 'pending')

    def test_arrival_meal_exit_sequence(self):
        req = self.request(at(10))['request']
        with now_is(at(10)):
            ci.decide(req.pk, self.hq, approve=True)
        self.part.refresh_from_db()
        self.assertEqual(self.part.status, 'attended')
        self.assertTrue(ShiftAttendance.objects.filter(user=self.volunteer, shift=self.shift, entered_at=at(10)).exists())

        req = self.request(at(13))['request']
        self.assertEqual(req.kind, 'meal')
        with now_is(at(13)):
            ci.decide(req.pk, self.leader, approve=True)
        self.assertTrue(ShiftMeal.objects.filter(user=self.volunteer, shift=self.shift).exists())

        req = self.request(at(16))['request']
        self.assertEqual(req.kind, 'exit')
        with now_is(at(16)):
            ci.decide(req.pk, self.leader, approve=True)
        self.part.refresh_from_db()
        self.assertEqual(self.part.hours, 6)
        with now_is(at(16)):
            self.assertEqual(ci.checkin_target(self.volunteer)['error'], 'done')

    def test_rejected_request_changes_nothing(self):
        req = self.request()['request']
        ci.decide(req.pk, self.leader, approve=False)
        self.part.refresh_from_db()
        self.assertEqual(self.part.status, 'pending')
        req.refresh_from_db()
        self.assertEqual((req.status, req.messages_synced), ('rejected', False))

    def test_stranger_cannot_decide(self):
        req = self.request()['request']
        with self.assertRaises(PermissionDenied):
            ci.decide(req.pk, f.make_user(), approve=True)

    def test_second_decision_is_ignored(self):
        req = self.request()['request']
        with now_is(at(10)):
            ci.decide(req.pk, self.leader, approve=True)
            again = ci.decide(req.pk, self.hq, approve=False)
        self.assertEqual(again.status, 'approved')

    def test_marked_elsewhere_closes_pending_request(self):
        req = self.request()['request']
        Participation.objects.filter(pk=self.part.pk).update(status='attended')
        self.assertEqual(ci.close_satisfied_requests(), 1)
        req.refresh_from_db()
        self.assertEqual((req.status, req.messages_synced), ('closed', False))
        plan = ci.checkin_sync_plan()
        self.assertEqual([p['request'].pk for p in plan], [req.pk])


class RollCallTests(CheckinBase):
    def setUp(self):
        super().setUp()
        self.second = f.make_user(last_name='Абрамов', first_name='Пётр')
        f.make_application(self.position, user=self.second, status='approved', shifts=[self.shift])
        f.make_participation(self.second, self.shift, status='pending', hours=0)

    def test_only_team_lead_of_position(self):
        with self.assertRaises(PermissionDenied):
            ci.start_roll_call(self.hq, self.shift.pk, chat_id=333)

    def test_unmarked_alphabetical_first_then_marked(self):
        Participation.objects.filter(pk=self.part.pk).update(status='attended')
        rc = ci.start_roll_call(self.leader, self.shift.pk, chat_id=222)
        view = ci.roll_call_view(rc)
        self.assertEqual([e['name'] for e in view['pending']], ['Абрамов Пётр'])
        self.assertEqual([(e['name'], e['status']) for e in view['marked']], [('Иванова Мария', 'attended')])
        self.assertEqual(view['stats'], {'total': 2, 'arrived': 1, 'marked': 1, 'left': 1})

    def test_mark_sets_status_and_plans_message_move(self):
        rc = ci.start_roll_call(self.leader, self.shift.pk, chat_id=222)
        entry = rc.entries.get(user=self.second)
        ci.roll_call_mark(self.leader, entry.pk, 'absent_excused')
        self.assertEqual(Participation.objects.get(user=self.second, event_day=self.shift).status, 'absent_excused')
        moves = ci.roll_call_changes(rc)
        self.assertEqual([(m['entry'].pk, m['status']) for m in moves], [(entry.pk, 'absent_excused')])

    def test_self_checkin_approved_moves_volunteer_in_roll_call(self):
        rc = ci.start_roll_call(self.leader, self.shift.pk, chat_id=222)
        with now_is(at(10)):
            req = ci.request_checkin(self.volunteer)['request']
            ci.decide(req.pk, self.leader, approve=True)
        moves = ci.roll_call_changes(rc)
        self.assertEqual([m['status'] for m in moves], ['attended'])
        self.assertIn(rc.pk, [r.pk for r in ci.active_roll_calls()])
