"""/events (решение 2026-11-13): «есть такое-то мероприятие, и на него функции» — по
функции в строку «название — даты через запятую», функции кнопками; по кнопке —
карточка функции со сменами и подачей заявки. При выборе смены, пересекающейся с уже
поданными заявками, бот предупреждает: подать можно, работать — только на одной."""
from datetime import datetime, timedelta

from django.test import TestCase
from django.utils import timezone

from blog.models import EventGroup
from tg_bot import services, keyboards as kb
from tg_bot.handlers.volunteer import event_group_text, function_card_text
from . import factories as f


def at(day_offset, hour):
    base = timezone.make_aware(datetime.combine(timezone.localdate() + timedelta(days=day_offset), datetime.min.time()))
    return base + timedelta(hours=hour)


class BotEventsGroupedTests(TestCase):
    def setUp(self):
        self.group = EventGroup.objects.create(title='Студенческий кубок')
        self.pack = f.make_event(title='Выдача пакетов', event_group=self.group)
        self.start = f.make_event(title='Старт', event_group=self.group)
        self.p1 = f.make_shift(self.pack, day=at(5, 0).date(), start_time=at(5, 7), end_time=at(5, 16))
        self.p2 = f.make_shift(self.pack, day=at(6, 0).date(), start_time=at(6, 7), end_time=at(6, 16))
        self.s1 = f.make_shift(self.start, day=at(5, 0).date(), start_time=at(5, 9), end_time=at(5, 17))
        self.user = f.make_user()

    def test_groups_with_functions_and_dates(self):
        groups = services.open_event_groups(self.user.id)
        group = next(g for g in groups if g['title'] == 'Студенческий кубок')
        text = event_group_text(group)
        self.assertIn('Студенческий кубок', text)
        self.assertIn(f'Выдача пакетов — {self.p1.day:%d.%m}, {self.p2.day:%d.%m}', text)
        self.assertIn(f'Старт — {self.s1.day:%d.%m}', text)
        buttons = [b.text for row in kb.function_buttons(group['functions']).inline_keyboard for b in row]
        self.assertEqual(sorted(buttons), ['Выдача пакетов', 'Старт'])

    def test_function_card_lists_shifts_with_time(self):
        card = services.function_card(self.user.id, self.pack.id)
        text = function_card_text(card)
        self.assertIn('Выдача пакетов', text)
        self.assertIn(f'{self.p1.day:%d.%m} 07:00–16:00', text)

    def test_overlap_warning_before_applying(self):
        f.make_application(self.start, user=self.user, status='new', shifts=[self.s1])
        warning = services.overlap_warning(self.user.id, self.pack.id)
        self.assertIn('Старт', warning)
        self.assertIn('только на одной', warning)

    def test_no_warning_without_overlap(self):
        self.assertEqual(services.overlap_warning(self.user.id, self.pack.id), '')
