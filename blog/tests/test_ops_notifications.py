"""Оповещения пользователям в техническом боте (REQ-ADM-005; documentation/specs/admin.md).

Как в жизни: вечером бот рассылает напоминание о завтрашней смене всем её участникам —
в техбот приходит одно сообщение со списком получателей, а не по сообщению на человека.
Разные смены — разные сообщения. Кому тема не нужна — выключает её в /settings.
Если запись события сломалась, человек своё напоминание всё равно получает.
"""
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest import mock

from aiogram.exceptions import TelegramForbiddenError
from asgiref.sync import async_to_sync
from django.test import TestCase
from django.utils import timezone

from blog.models import BotOutbox, OpsEvent, OpsSubscriber
from blog.services import shift_reminders
from ops_bot import sender
from tg_bot import notifier
from . import factories as f


class FakeBot:
    def __init__(self, fail_for=()):
        self.sent = []
        self.fail_for = set(fail_for)

    async def send_message(self, chat_id, text, reply_markup=None, **kwargs):
        if str(chat_id) in self.fail_for:
            raise TelegramForbiddenError(method=mock.Mock(), message='Forbidden: bot was blocked by the user')
        self.sent.append((str(chat_id), text))
        return SimpleNamespace(chat=SimpleNamespace(id=chat_id), message_id=len(self.sent))


def msk(y, m, d, hh, mm=0):
    return timezone.make_aware(datetime(y, m, d, hh, mm))


def run_outbox(bot=None):
    bot = bot or FakeBot()
    for _ in range(3):
        async_to_sync(notifier._process_outbox_batch)(bot)
    return bot


def ops_messages(now=None):
    """То, что техбот разошлёт (после окна группировки)."""
    events, _ = sender._take_events(now=now or timezone.now() + timedelta(seconds=61))
    return [text for _, kind, text in events if kind == 'notifications']


class EventRecordTests(TestCase):
    def test_send_writes_event(self):
        """REQ-ADM-005: фактическая отправка → событие темы notifications с получателем и текстом."""
        user = f.make_user(telegram_id='810001', first_name='Иван', last_name='Иванов', telegram_username='ivan')
        BotOutbox.objects.create(chat_id='810001', text='Привет от платформы', kind='manual')
        run_outbox()
        [event] = OpsEvent.objects.filter(kind='notifications')
        self.assertEqual(event.payload['user_id'], user.pk)
        self.assertEqual(event.payload['username'], 'ivan')
        self.assertTrue(event.payload['ok'])
        self.assertIn('Привет от платформы', event.payload['short'])

    def test_not_written_before_send(self):
        BotOutbox.objects.create(chat_id='810001', text='позже', send_after=timezone.now() + timedelta(hours=1))
        run_outbox()
        self.assertFalse(OpsEvent.objects.filter(kind='notifications').exists())

    def test_telemetry_failure_does_not_break_sending(self):
        """REQ-ADM-005: сбой записи события не мешает отправке пользователю."""
        item = BotOutbox.objects.create(chat_id='810001', text='Важное')
        with mock.patch('data_base.data_controller.create_ops_event', side_effect=RuntimeError('db down')):
            bot = run_outbox()
        self.assertEqual(bot.sent, [('810001', 'Важное')])
        item.refresh_from_db()
        self.assertEqual(item.status, 'sent')

    def test_blocked_user_is_reported_as_not_delivered(self):
        f.make_user(telegram_id='810009', first_name='Пётр', last_name='Блоков')
        BotOutbox.objects.create(chat_id='810009', text='Не дойдёт', kind='manual')
        run_outbox(FakeBot(fail_for={'810009'}))
        [event] = OpsEvent.objects.filter(kind='notifications')
        self.assertFalse(event.payload['ok'])
        [text] = ops_messages()
        self.assertIn('не доставлено', text)
        self.assertIn('Блоков', text)


class GroupingTests(TestCase):
    def setUp(self):
        self.event = f.make_event(title='Забег Весна')

    def shift_with(self, hour, n, base):
        start = msk(2030, 5, 10, hour)
        shift = f.make_shift(self.event, day=start.date(), start_time=start, end_time=start + timedelta(hours=3))
        for i in range(n):
            user = f.make_user(telegram_id=str(base + i), last_name=f'Участник{base + i}')
            f.make_application(self.event, user=user, status='approved', shifts=[shift])
        return shift

    def test_ten_reminders_of_one_shift_make_one_message(self):
        """REQ-ADM-005: 10 напоминаний об одной смене → одно сообщение техбота со списком."""
        self.shift_with(9, 10, 820000)
        shift_reminders.enqueue_due_shift_reminders(now=msk(2030, 5, 9, 20, 0))
        run_outbox()
        self.assertEqual(OpsEvent.objects.filter(kind='notifications').count(), 10)
        [text] = ops_messages()
        self.assertIn('Напоминание о смене', text)
        self.assertIn('отправлено 10', text)
        for i in range(10):
            self.assertIn(f'Участник{820000 + i}', text)
        events, _ = sender._take_events(now=timezone.now() + timedelta(seconds=61))
        async_to_sync(sender._deliver)(FakeBot(), events)
        self.assertFalse(OpsEvent.objects.filter(kind='notifications', sent_at__isnull=True).exists())

    def test_different_shifts_make_different_messages(self):
        self.shift_with(9, 3, 830000)
        self.shift_with(14, 2, 831000)
        shift_reminders.enqueue_due_shift_reminders(now=msk(2030, 5, 9, 20, 0))
        run_outbox()
        texts = ops_messages()
        self.assertEqual(len(texts), 2)
        self.assertEqual(sorted('отправлено 3' in t for t in texts), [False, True])

    def test_group_waits_for_window(self):
        """Пока окно группы открыто, сообщение не уходит — ждём остальных получателей."""
        self.shift_with(9, 2, 840000)
        shift_reminders.enqueue_due_shift_reminders(now=msk(2030, 5, 9, 20, 0))
        run_outbox()
        self.assertEqual(ops_messages(now=timezone.now()), [])
        self.assertEqual(len(ops_messages()), 1)

    def test_long_list_is_truncated(self):
        self.shift_with(9, 45, 850000)
        shift_reminders.enqueue_due_shift_reminders(now=msk(2030, 5, 9, 20, 0))
        run_outbox()
        [text] = ops_messages()
        self.assertIn('и ещё', text)
        self.assertLess(len(text), 4000)


class TopicTests(TestCase):
    def test_topic_off_not_delivered(self):
        """REQ-ADM-005: тема выключена у подписчика → не приходит; у остальных — приходит."""
        OpsSubscriber.objects.create(telegram_id='1', username='on')
        OpsSubscriber.objects.create(telegram_id='2', username='off', topics={'notifications': False})
        f.make_user(telegram_id='860001')
        BotOutbox.objects.create(chat_id='860001', text='Текст', kind='manual')
        run_outbox()
        events, _ = sender._take_events(now=timezone.now() + timedelta(seconds=61))
        bot = FakeBot()
        async_to_sync(sender._deliver)(bot, events)
        self.assertEqual([chat for chat, _ in bot.sent], ['1'])

    def test_topic_in_settings(self):
        from blog.services import ops_bot as svc
        subscriber = OpsSubscriber.objects.create(telegram_id='3', username='x')
        self.assertIn('Оповещения пользователям', svc.settings_text(subscriber))
        svc.toggle(subscriber, 'notifications')
        subscriber.refresh_from_db()
        self.assertFalse(subscriber.wants('notifications'))
