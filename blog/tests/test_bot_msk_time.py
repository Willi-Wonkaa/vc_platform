"""Время смен в боте — по Москве: смена 07:15 МСК не должна показываться как 04:15 (UTC)."""
from datetime import datetime, timedelta, timezone as dt_timezone

from django.test import TestCase
from django.utils import timezone

from blog.services.formatting import fmt_time
from tg_bot import keyboards as kb
from . import factories as f


class BotShiftTimeIsMoscowTests(TestCase):
    def test_shift_buttons_show_moscow_time(self):
        start = timezone.make_aware(datetime(2030, 11, 14, 7, 15))
        shift = f.make_shift(f.make_event(), day=start.date(), start_time=start, end_time=start + timedelta(hours=9, minutes=45))
        shift.refresh_from_db()  # из БД время приходит в UTC
        labels = [b.text for row in kb.shift_selection_keyboard(shift.event_id, [shift], set()).inline_keyboard for b in row]
        self.assertTrue(any('07:15–17:00' in label for label in labels), labels)

    def test_fmt_time_converts_to_moscow(self):
        utc = datetime(2030, 11, 14, 4, 15, tzinfo=dt_timezone.utc)
        self.assertEqual(fmt_time(utc), '07:15')
