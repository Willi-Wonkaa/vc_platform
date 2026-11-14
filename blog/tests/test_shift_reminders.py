"""Напоминания о смене в Telegram: накануне в 20:00, за 3 часа и за 30 минут (с QR).

Получатели — люди с одобренным решением по смене (ApplicationShiftDecision.approved).
Каждое напоминание уходит один раз; если человека одобрили поздно, приходит только
самое свежее из наступивших, без пачки устаревших."""
from datetime import datetime, timedelta

from django.test import TestCase, override_settings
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


@override_settings(WEBAPP_URL='https://vc.example.ru')
class TeamLeadScannerLinkTests(TestCase):
    """2026-11-13: за 30 минут до смены тим-лидеру функции — не его QR, а ссылка сразу на
    сканер QR: вход без пароля, многоразовая, живёт час, с предупреждением не передавать."""

    def setUp(self):
        self.event = f.make_event(title='Забег Весна')
        start = msk(2030, 5, 10, 9, 0)
        self.shift = f.make_shift(self.event, day=start.date(), start_time=start, end_time=start + timedelta(hours=4))
        self.leader = f.make_team_leader(telegram_id='555010')
        f.assign_team_leader(self.event, self.leader)
        self.volunteer = f.make_user(telegram_id='555011')
        f.make_application(self.event, user=self.volunteer, status='approved', shifts=[self.shift])

    def texts(self, chat_id, *moments):
        for moment in moments:
            shift_reminders.enqueue_due_shift_reminders(now=moment)
        return list(BotOutbox.objects.filter(chat_id=chat_id).values_list('text', flat=True))

    def scanner_url(self, text):
        import re
        match = re.search(r'href="https://vc\.example\.ru(/auth/tg/[0-9a-f-]+/\?next=[^"]+)"', text)
        self.assertIsNotNone(match, text)
        return match.group(1).replace('&amp;', '&')

    def test_leader_gets_scanner_link_instead_of_own_qr(self):
        [text] = self.texts('555010', msk(2030, 5, 10, 8, 30))
        self.assertNotIn('/get_qr', text)
        self.assertIn('нельзя передавать', text)
        self.assertIn('/management/scanner/', self.scanner_url(text))
        [volunteer_text] = self.texts('555011')
        self.assertIn('/get_qr', volunteer_text)

    def test_leader_already_on_the_shift_gets_link_once(self):
        f.make_application(self.event, user=self.leader, status='approved', shifts=[self.shift])
        texts = self.texts('555010', msk(2030, 5, 10, 8, 30), msk(2030, 5, 10, 8, 31))
        self.assertEqual(len(texts), 1)
        self.scanner_url(texts[0])

    def test_link_works_many_times_for_an_hour(self):
        url = self.scanner_url(self.texts('555010', msk(2030, 5, 10, 8, 30))[0])
        from blog.models import TelegramAuthToken
        TelegramAuthToken.objects.update(expires_at=timezone.now() + timedelta(minutes=50))
        for _ in range(2):
            self.client.logout()
            response = self.client.get(url)
            self.assertRedirects(response, '/management/scanner/', fetch_redirect_response=False)
            self.assertEqual(int(self.client.session['_auth_user_id']), self.leader.pk)
        TelegramAuthToken.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        self.client.logout()
        self.client.get(url)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_link_lives_one_hour(self):
        from blog.models import TelegramAuthToken
        self.texts('555010', msk(2030, 5, 10, 8, 30))
        token = TelegramAuthToken.objects.get(user=self.leader)
        self.assertTrue(token.reusable)
        self.assertAlmostEqual((token.expires_at - token.created_at).total_seconds(), 3600, delta=5)


class CheckinInRemindersTests(TestCase):
    """2026-11-15: перед сменой — упор на то, как удобно отметиться через бота.
    Волонтёр: «✋ Отметиться на смене» (/checkin) у тим-лидера или в штабе, тем же — обед
    и уход; QR — запасной путь. Тим-лидер: перекличка /rollcall, запросы волонтёров
    подтверждаются кнопкой, сканер — по ссылке."""

    def setUp(self):
        self.event = f.make_event(title='Забег Весна')
        start = msk(2030, 5, 10, 9, 0)
        self.shift = f.make_shift(self.event, day=start.date(), start_time=start, end_time=start + timedelta(hours=4))
        self.volunteer = f.make_user(telegram_id='555101')
        f.make_application(self.event, user=self.volunteer, status='approved', shifts=[self.shift])
        self.leader = f.make_team_leader(telegram_id='555102')
        f.assign_team_leader(self.event, self.leader)

    def text_at(self, chat_id, moment):
        shift_reminders.enqueue_due_shift_reminders(now=moment)
        return BotOutbox.objects.filter(chat_id=chat_id).order_by('-pk').first().text

    def test_evening_tells_check_in_is_one_button(self):
        text = self.text_at('555101', msk(2030, 5, 9, 20, 0))
        self.assertIn('Отметиться на смене', text)

    def test_morning_explains_how_to_check_in(self):
        text = self.text_at('555101', msk(2030, 5, 10, 6, 0))
        for part in ('✋ Отметиться на смене', '/checkin', 'обед', '/get_qr'):
            self.assertIn(part, text)

    def test_thirty_minutes_check_in_is_open(self):
        text = self.text_at('555101', msk(2030, 5, 10, 8, 30))
        self.assertIn('Отметка открыта', text)
        self.assertIn('/checkin', text)

    @override_settings(WEBAPP_URL='')
    def test_leader_gets_roll_call_even_without_site_link(self):
        text = self.text_at('555102', msk(2030, 5, 10, 8, 30))
        self.assertIn('/rollcall', text)
        self.assertIn('подтверди', text.lower())
        self.assertNotIn('/get_qr', text)

    @override_settings(WEBAPP_URL='https://vc.example.ru')
    def test_leader_gets_roll_call_and_scanner(self):
        text = self.text_at('555102', msk(2030, 5, 10, 8, 30))
        self.assertIn('/rollcall', text)
        self.assertIn('Открыть сканер QR', text)

    def test_qr_goes_first_then_telegram_check_in(self):
        """2026-11-15: сначала вариант с QR-кодом, потом — через Telegram."""
        morning = self.text_at('555101', msk(2030, 5, 10, 6, 0))
        self.assertLess(morning.index('/get_qr'), morning.index('/checkin'))
        soon = self.text_at('555101', msk(2030, 5, 10, 8, 30))
        self.assertLess(soon.index('/get_qr'), soon.index('/checkin'))

    @override_settings(WEBAPP_URL='https://vc.example.ru')
    def test_leader_scanner_first_then_bot(self):
        morning = self.text_at('555102', msk(2030, 5, 10, 6, 0))
        self.assertLess(morning.index('сканер QR'), morning.index('/rollcall'))
        soon = self.text_at('555102', msk(2030, 5, 10, 8, 30))
        self.assertLess(soon.index('Открыть сканер QR'), soon.index('/rollcall'))
