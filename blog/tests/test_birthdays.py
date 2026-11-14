"""Дни рождения (решение 2026-11-14).

- Всем пользователям бота в 10:00 по Москве — короткое поздравление от бегового сообщества.
- Тим-лидерам позиции — заранее (смена в ближайшие 3 дня), если день рождения
  волонтёра в день смены или за 1–3 дня до неё: поздравить на смене, вау-эффект.
- Каждое — один раз в год на человека.
"""
import datetime
from unittest import mock

from django.test import TestCase
from django.utils import timezone

from blog.models import BotOutbox
from blog.services import birthdays
from . import factories as f


def moment(day, hour):
    return timezone.make_aware(datetime.datetime.combine(day, datetime.time(hour)))


def run_at(day, hour):
    with mock.patch('blog.services.birthdays.timezone.now', return_value=moment(day, hour)):
        return birthdays.enqueue_due_birthdays()


TODAY = datetime.date(2026, 11, 14)


class GreetingTests(TestCase):
    def test_greets_at_ten_once(self):
        user = f.make_user(telegram_id='5001', birthday=datetime.date(1999, 11, 14))
        f.make_user(telegram_id='5002', birthday=datetime.date(1999, 11, 15))
        self.assertEqual(run_at(TODAY, 9), 0, 'до 10:00 не поздравляем')
        run_at(TODAY, 10)
        texts = list(BotOutbox.objects.filter(chat_id='5001').values_list('text', flat=True))
        self.assertEqual(len(texts), 1)
        self.assertIn('С днём рождения', texts[0])
        self.assertFalse(BotOutbox.objects.filter(chat_id='5002').exists())
        run_at(TODAY, 11)
        self.assertEqual(BotOutbox.objects.filter(chat_id='5001').count(), 1)
        self.assertTrue(user.pk)

    def test_feb_29_greeted_on_feb_28_in_common_year(self):
        f.make_user(telegram_id='5003', birthday=datetime.date(2000, 2, 29))
        run_at(datetime.date(2027, 2, 28), 10)
        self.assertTrue(BotOutbox.objects.filter(chat_id='5003').exists())


class TeamHeadsUpTests(TestCase):
    def setUp(self):
        self.event = f.make_event(title='Финиш')
        self.leader = f.make_team_leader(telegram_id='6001')
        f.assign_team_leader(self.event, self.leader)

    def shift_on(self, day):
        start = moment(day, 8)
        return f.make_shift(self.event, day=day, start_time=start, end_time=start + datetime.timedelta(hours=6))

    def test_birthday_on_shift_day_told_to_team_lead_once(self):
        shift = self.shift_on(TODAY + datetime.timedelta(days=2))
        volunteer = f.make_user(last_name='Иванова', first_name='Мария', birthday=datetime.date(2001, 11, 16))
        f.make_participation(volunteer, shift, status='pending', hours=0)
        run_at(TODAY, 10)
        texts = list(BotOutbox.objects.filter(chat_id='6001').values_list('text', flat=True))
        self.assertEqual(len(texts), 1)
        self.assertIn('Иванова Мария', texts[0])
        self.assertIn('в день смены', texts[0])
        run_at(TODAY + datetime.timedelta(days=1), 10)
        self.assertEqual(BotOutbox.objects.filter(chat_id='6001').count(), 1)

    def test_birthday_three_days_before_shift(self):
        shift = self.shift_on(TODAY + datetime.timedelta(days=1))
        volunteer = f.make_user(last_name='Петров', birthday=datetime.date(1990, 11, 12))
        f.make_participation(volunteer, shift, status='pending', hours=0)
        run_at(TODAY, 10)
        text = BotOutbox.objects.get(chat_id='6001').text
        self.assertIn('12.11', text)

    def test_older_birthday_ignored(self):
        shift = self.shift_on(TODAY + datetime.timedelta(days=1))
        volunteer = f.make_user(birthday=datetime.date(1990, 11, 10))
        f.make_participation(volunteer, shift, status='pending', hours=0)
        run_at(TODAY, 10)
        self.assertFalse(BotOutbox.objects.filter(chat_id='6001').exists())
