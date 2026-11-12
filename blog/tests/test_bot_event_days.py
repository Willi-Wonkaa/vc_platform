"""Карточка мероприятия в боте показывает все дни с открытым набором, а не только
ближайший: иначе записавшиеся на 15.11 думали, что регистрации на 15.11 ещё нет."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from blog.models import EventGroup
from tg_bot import services
from . import factories as f


class OpenEventDaysTests(TestCase):
    def setUp(self):
        self.group = EventGroup.objects.create(title='Студенческий кубок')
        self.event = f.make_event(title='Выдача пакетов', event_group=self.group)
        self.day1 = f.make_shift(self.event, days_from_now=3)
        self.day2 = f.make_shift(self.event, days_from_now=4)
        f.make_shift(self.event, days_from_now=5, recruit_status='closed')

    def item(self):
        return next(e for e in services.open_events() if e['id'] == self.event.id)

    def test_all_open_days_listed(self):
        self.assertEqual(self.item()['days'], [self.day1.day, self.day2.day])

    def test_card_names_event_and_function(self):
        self.assertEqual(self.item()['title'], 'Студенческий кубок · Выдача пакетов')
