"""Напоминания о смене в Telegram: накануне в 20:00, за 3 часа и за 30 минут (с QR).

Получатели — люди с одобренным решением по смене (ApplicationShiftDecision.approved).
Каждое напоминание уходит один раз; если человека одобрили поздно, приходит только
самое свежее из наступивших, без пачки устаревших."""
from datetime import datetime, timedelta

from django.test import TestCase
from django.utils import timezone

from blog.models import BotOutbox, ShiftReminder
from blog.services import shift_reminders
from . import factories as f


def msk(y, m, d, hh, mm=0):
    return timezone.make_aware(datetime(y, m, d, hh, mm))


class ShiftReminderTests(TestCase):
    def setUp(self):
        self.event = f.make_event(title='Забег Весна')
        start = msk(2030, 5, 10, 9, 0)
        self.shift = f.make_shift(self.event, day=start.date(), start_time=start,
                                  end_time=start + timedelta(hours=4))
        self.user = f.make_user(telegram_id='555001')
        f.make_application(self.event, user=self.user, status='approved', shifts=[self.shift])

    def run_at(self, when):
        return shift_reminders.enqueue_due_shift_reminders(now=when)

    def texts(self):
        return list(BotOutbox.objects.filter(chat_id='555001').values_list('text', flat=True))

    def test_nothing_before_evening_of_previous_day(self):
        self.run_at(msk(2030, 5, 9, 19, 59))
        self.assertEqual(self.texts(), [])

    def test_evening_before_reminds_about_tomorrow(self):
        self.run_at(msk(2030, 5, 9, 20, 0))
        [text] = self.texts()
        self.assertIn('Завтра', text)
        self.assertIn('Забег Весна', text)
        self.assertIn('09:00', text)

    def test_each_reminder_is_sent_once(self):
        self.run_at(msk(2030, 5, 9, 20, 0))
        self.run_at(msk(2030, 5, 9, 20, 1))
        self.assertEqual(len(self.texts()), 1)

    def test_morning_three_hours_before(self):
        self.run_at(msk(2030, 5, 9, 20, 0))
        self.run_at(msk(2030, 5, 10, 6, 0))
        self.assertEqual(len(self.texts()), 2)
        self.assertIn('3 часа', self.texts()[1])

    def test_thirty_minutes_before_suggests_qr(self):
        self.run_at(msk(2030, 5, 9, 20, 0))
        self.run_at(msk(2030, 5, 10, 6, 0))
        self.run_at(msk(2030, 5, 10, 8, 30))
        last = self.texts()[2]
        self.assertIn('QR', last)
        self.assertIn('/get_qr', last)

    def test_late_approval_gets_only_latest_reminder(self):
        self.run_at(msk(2030, 5, 10, 8, 40))
        [text] = self.texts()
        self.assertIn('/get_qr', text)
        self.assertEqual(ShiftReminder.objects.filter(user=self.user, shift=self.shift).count(), 3)

    def test_no_reminders_after_shift_started(self):
        self.run_at(msk(2030, 5, 10, 9, 1))
        self.assertEqual(self.texts(), [])

    def test_not_approved_people_are_not_reminded(self):
        other = f.make_user(telegram_id='555002')
        f.make_application(self.event, user=other, status='new', shifts=[self.shift])
        self.run_at(msk(2030, 5, 9, 20, 0))
        self.assertFalse(BotOutbox.objects.filter(chat_id='555002').exists())

    def test_users_without_telegram_chat_are_skipped(self):
        web_user = f.make_user(telegram_id='web_register:abc')
        f.make_application(self.event, user=web_user, status='approved', shifts=[self.shift])
        self.run_at(msk(2030, 5, 9, 20, 0))
        self.assertFalse(BotOutbox.objects.filter(chat_id='web_register:abc').exists())


class ReminderTimeAndPlaceTests(TestCase):
    """2026-11-13: в каждом напоминании — время смены (начало–конец) и место со ссылкой на
    карту, чтобы никто не перепутал точку. Своей ссылки у локации нет — поиск в Яндекс.Картах;
    у смены нет локации — локация позиции."""

    def setUp(self):
        self.location = f.make_location('Лужники, Южный вход')
        self.location.map_link = 'https://yandex.ru/maps/-/ABC'
        self.location.save()
        self.event = f.make_event(title='Забег Весна')
        start = msk(2030, 5, 10, 9, 0)
        self.shift = f.make_shift(self.event, day=start.date(), start_time=start,
                                  end_time=start + timedelta(hours=4), location=self.location)
        self.user = f.make_user(telegram_id='555002')
        f.make_application(self.event, user=self.user, status='approved', shifts=[self.shift])

    def texts(self, *moments):
        for moment in moments:
            shift_reminders.enqueue_due_shift_reminders(now=moment)
        return list(BotOutbox.objects.filter(chat_id='555002').values_list('text', flat=True))

    def test_every_reminder_has_time_range_and_place_link(self):
        texts = self.texts(msk(2030, 5, 9, 20, 0), msk(2030, 5, 10, 6, 0), msk(2030, 5, 10, 8, 30))
        self.assertEqual(len(texts), 3)
        for text in texts:
            self.assertIn('09:00–13:00', text)
            self.assertIn('href="https://yandex.ru/maps/-/ABC"', text)
            self.assertIn('Лужники, Южный вход', text)

    def test_location_without_link_gets_map_search(self):
        self.location.map_link = None
        self.location.save()
        [text] = self.texts(msk(2030, 5, 9, 20, 0))
        self.assertIn('https://yandex.ru/maps/?text=', text)

    def test_shift_without_location_uses_position_location(self):
        self.shift.location = None
        self.shift.save()
        self.event.location = self.location
        self.event.save()
        [text] = self.texts(msk(2030, 5, 9, 20, 0))
        self.assertIn('Лужники, Южный вход', text)
