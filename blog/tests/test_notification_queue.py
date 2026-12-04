"""Очередь оповещений для техадмина (REQ-ADM-004; documentation/specs/admin.md).

Как в жизни: техадмин открывает «Очередь оповещений» и видит, что и кому бот пришлёт — и то,
что уже стоит в bot_outbox, и то, что система отправит сама по расписанию (напоминания о
сменах, запрос оценки, дни рождения). Может отправить что-то сразу (и планировщик потом не
продублирует), добавить своё сообщение к сроку и отменить ожидающее.
"""
import datetime
from datetime import timedelta
from types import SimpleNamespace

from asgiref.sync import async_to_sync
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import BotOutbox, ShiftReminder
from blog.services import notification_queue as nq
from blog.services import shift_reminders
from tg_bot import notifier
from . import factories as f
from .react_payloads import payload

TECH_ID = '900'


class FakeBot:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat_id, text, reply_markup=None, **kwargs):
        self.sent.append((chat_id, text, reply_markup))
        return SimpleNamespace(chat=SimpleNamespace(id=chat_id), message_id=len(self.sent))


def run_outbox():
    bot = FakeBot()
    async_to_sync(notifier._process_outbox_batch)(bot)
    return bot.sent


@override_settings(ANALYTICS_ADMIN_TG_IDS=[TECH_ID])
class QueueBase(TestCase):
    def setUp(self):
        self.admin = f.make_user(telegram_id=TECH_ID)
        now = timezone.now()
        # Смена через 3 дня — все три напоминания (накануне / за 3 ч / за 30 мин) ещё впереди.
        self.event = f.make_event(title='Забег Весна')
        self.shift = f.make_shift(self.event, days_from_now=3)
        self.anna = f.make_user(telegram_id='710001', first_name='Анна', last_name='Петрова')
        f.make_application(self.event, user=self.anna, status='approved', shifts=[self.shift])
        # Смена закончилась час назад, Борис отмечен «был» — запрос оценки уйдёт через 2 часа.
        self.past_event = f.make_event(title='Ночной марафон')
        past = f.make_shift(self.past_event, days_from_now=0, start_time=now - timedelta(hours=5),
                            end_time=now - timedelta(hours=1))
        self.boris = f.make_user(telegram_id='710002', first_name='Борис', last_name='Сидоров')
        f.make_participation(self.boris, past)
        # День рождения у Веры послезавтра — поздравление в 10:00 того дня.
        in_two = timezone.localdate() + timedelta(days=2)
        self.vera = f.make_user(telegram_id='710003', first_name='Вера', last_name='Козлова',
                                birthday=datetime.date(2000, in_two.month, in_two.day))
        # Уже в очереди: обычное сообщение Анне.
        self.queued = BotOutbox.objects.create(chat_id='710001', text='Сообщение из очереди')

    def keys(self, **kw):
        return [i.key for i in nq.collect(**kw)]


class AccessTests(QueueBase):
    def test_tech_admin_200_manager_403(self):
        """REQ-ADM-004: страница и действия — только техадмину."""
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('tech_notifications')).status_code, 200)
        self.client.force_login(f.make_manager())
        self.assertEqual(self.client.get(reverse('tech_notifications')).status_code, 403)
        self.assertEqual(self.client.post(reverse('tech_notifications_cancel'), {'id': self.queued.pk}).status_code, 403)
        self.assertEqual(self.client.post(reverse('tech_notifications_send'), {'key': f'outbox:{self.queued.pk}'}).status_code, 403)
        self.assertEqual(self.client.post(reverse('tech_notifications_add'),
                                          {'users': self.anna.pk, 'text': 'x'}).status_code, 403)
        self.queued.refresh_from_db()
        self.assertEqual(self.queued.status, 'pending')

    def test_card_on_special_page(self):
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('tech_special')), reverse('tech_notifications'))


class ListingTests(QueueBase):
    def test_queue_and_forecast_of_schedulers_are_shown(self):
        """REQ-ADM-004: в одной таблице — очередь и прогноз планировщиков с расчётным временем."""
        items = nq.collect()
        by_kind = {}
        for item in items:
            by_kind.setdefault(item.kind, []).append(item)
        self.assertEqual([i.status for i in by_kind['other']], ['pending'])
        reminders = by_kind['shift_reminder']
        self.assertEqual(len(reminders), 3)
        self.assertTrue(all(i.user == self.anna and i.status == 'planned' and i.queued_at is None for i in reminders))
        self.assertIn('Забег Весна', reminders[0].text)
        [feedback] = by_kind['feedback_request']
        self.assertEqual(feedback.user, self.boris)
        self.assertGreater(feedback.when, timezone.now() + timedelta(hours=1, minutes=50))
        [greeting] = by_kind['birthday_greeting']
        self.assertEqual(greeting.user, self.vera)
        self.assertEqual(timezone.localtime(greeting.when).hour, 10)
        # По времени: сначала то, что уже в очереди.
        self.assertEqual(items[0].key, f'outbox:{self.queued.pk}')
        self.assertEqual([i.when for i in items], sorted(i.when for i in items))

    def test_page_renders_table(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('tech_notifications'))
        rows = payload(self, response)['rows']
        self.assertIn('Сообщение из очереди', {row['shortText'] for row in rows})
        self.assertIn('Напоминание о смене', {row['kind'] for row in rows})
        self.assertIn('по расписанию', {row['queued'] for row in rows})
        self.assertTrue(all(row['sortWhen'] for row in rows))

    def test_forecast_writes_nothing(self):
        nq.collect()
        self.assertEqual(BotOutbox.objects.count(), 1)
        self.assertFalse(ShiftReminder.objects.exists())

    def test_filter_by_people(self):
        """REQ-ADM-004: фильтр по людям (user-picker)."""
        items = nq.collect(user_ids=[self.anna.pk])
        self.assertTrue(items)
        self.assertTrue(all(i.user == self.anna for i in items))
        self.client.force_login(self.admin)
        response = self.client.get(reverse('tech_notifications'), {'user': [self.boris.pk]})
        rows = payload(self, response)['rows']
        self.assertTrue(rows)
        self.assertTrue(all(row['name'] == self.boris.full_name for row in rows))
        self.assertNotIn('Сообщение из очереди', {row['shortText'] for row in rows})

    def test_filter_by_kind(self):
        """REQ-ADM-004: фильтр по типу оповещения."""
        items = nq.collect(kind='feedback_request')
        self.assertEqual([i.user for i in items], [self.boris])

    def test_default_limit_50_and_more(self):
        """REQ-ADM-004: по умолчанию ближайшие 50, «показать ещё» — следующие."""
        BotOutbox.objects.bulk_create([BotOutbox(chat_id='710001', text=f'm{i}') for i in range(60)])
        self.client.force_login(self.admin)
        response = self.client.get(reverse('tech_notifications'))
        self.assertEqual(len(response.context['items']), 50)
        self.assertEqual(payload(self, response)['more'], '?limit=100')
        response = self.client.get(reverse('tech_notifications'), {'limit': 100})
        self.assertEqual(len(response.context['items']), response.context['total'])
        self.assertGreater(response.context['total'], 60)

    def test_long_text_is_truncated(self):
        """REQ-ADM-004: длинный текст обрезается «текст текст.....», полный — в подсказке."""
        long = 'слово ' * 50
        BotOutbox.objects.create(chat_id='710001', text=long)
        [item] = [i for i in nq.collect() if i.text == long]
        self.assertTrue(item.short_text.endswith('.....'))
        self.assertLessEqual(len(item.short_text), nq.TEXT_LIMIT + 5)
        self.assertEqual(nq.shorten('коротко'), 'коротко')
        self.client.force_login(self.admin)
        response = self.client.get(reverse('tech_notifications'))
        row = next(row for row in payload(self, response)['rows'] if row['shortText'] == item.short_text)
        self.assertEqual(row['fullText'], long.strip())


class SendNowTests(QueueBase):
    def test_planned_reminder_sent_now_is_not_repeated_by_scheduler(self):
        """REQ-ADM-004: «Отправить сейчас» для запланированного — в очередь сразу и отметка
        планировщика, по расписанию второй раз не уйдёт."""
        [evening] = [i for i in nq.collect(kind='shift_reminder') if i.key.endswith(':evening')]
        self.client.force_login(self.admin)
        self.client.post(reverse('tech_notifications_send'), {'key': evening.key})
        self.assertEqual(BotOutbox.objects.filter(chat_id='710001', kind='shift_reminder').count(), 1)
        self.assertNotIn(evening.key, self.keys())
        # Наступило время вечернего напоминания — планировщик его не дублирует.
        shift_reminders.enqueue_due_shift_reminders(now=evening.when + timedelta(minutes=1))
        self.assertEqual(BotOutbox.objects.filter(chat_id='710001', kind='shift_reminder').count(), 1)
        # А следующее (за 3 часа) уходит как обычно.
        shift_reminders.enqueue_due_shift_reminders(now=self.shift.start_time - timedelta(hours=2, minutes=59))
        self.assertEqual(BotOutbox.objects.filter(chat_id='710001', kind='shift_reminder').count(), 2)

    def test_planned_feedback_sent_now_goes_with_rating_buttons_once(self):
        [feedback] = nq.collect(kind='feedback_request')
        self.assertTrue(nq.send_now(feedback.key, by=self.admin))
        sent = [row for row in run_outbox() if row[0] == '710002']
        self.assertEqual(len(sent), 1)
        self.assertIsNotNone(sent[0][2])  # кнопки 1–10
        # Срок наступил — notifier второй раз не спрашивает.
        bot = FakeBot()
        async_to_sync(notifier._process_feedback_requests)(bot)
        self.assertEqual(bot.sent, [])

    def test_planned_birthday_sent_now_not_repeated(self):
        [greeting] = nq.collect(kind='birthday_greeting')
        nq.send_now(greeting.key, by=self.admin)
        self.assertEqual(BotOutbox.objects.filter(chat_id='710003').count(), 1)
        # Осталась только запись очереди, из прогноза поздравление ушло.
        self.assertEqual([i.status for i in nq.collect(kind='birthday_greeting')], ['pending'])

    def test_queued_item_send_now_moves_deadline(self):
        item = BotOutbox.objects.create(chat_id='710001', text='позже', send_after=timezone.now() + timedelta(days=1))
        self.assertEqual([t for _, t, _ in run_outbox()], ['Сообщение из очереди'])
        self.client.force_login(self.admin)
        self.client.post(reverse('tech_notifications_send'), {'key': f'outbox:{item.pk}'})
        self.assertEqual([t for _, t, _ in run_outbox()], ['позже'])


class ManualAddTests(QueueBase):
    def add(self, when):
        self.client.force_login(self.admin)
        local = timezone.localtime(when)
        return self.client.post(reverse('tech_notifications_add'), {
            'users': [self.anna.pk, self.boris.pk], 'text': 'Ручное сообщение',
            'date': local.strftime('%Y-%m-%d'), 'time': local.strftime('%H:%M'),
        })

    def test_future_is_not_sent_before_time(self):
        """REQ-ADM-004: добавленное на будущее notifier не отправляет раньше срока."""
        self.queued.delete()
        self.add(timezone.now() + timedelta(hours=2))
        rows = BotOutbox.objects.filter(kind='manual')
        self.assertEqual(rows.count(), 2)
        self.assertTrue(all(r.created_by_id == self.admin.pk and r.send_after for r in rows))
        self.assertEqual(run_outbox(), [])
        manual = [i for i in nq.collect(kind='manual')]
        self.assertEqual({i.user for i in manual}, {self.anna, self.boris})
        self.assertTrue(all(i.status == 'pending' for i in manual))

    def test_past_time_is_sent(self):
        self.queued.delete()
        self.add(timezone.now() - timedelta(minutes=5))
        sent = run_outbox()
        self.assertEqual(sorted(c for c, _, _ in sent), ['710001', '710002'])

    def test_without_date_means_now(self):
        self.queued.delete()
        self.client.force_login(self.admin)
        self.client.post(reverse('tech_notifications_add'), {'users': [self.anna.pk], 'text': 'Сейчас'})
        self.assertEqual([t for _, t, _ in run_outbox()], ['Сейчас'])

    def test_empty_text_rejected(self):
        self.client.force_login(self.admin)
        self.client.post(reverse('tech_notifications_add'), {'users': [self.anna.pk], 'text': '  '})
        self.assertFalse(BotOutbox.objects.filter(kind='manual').exists())


class CancelTests(QueueBase):
    def test_cancel_pending(self):
        """REQ-ADM-004: отменённое не отправляется."""
        self.client.force_login(self.admin)
        self.client.post(reverse('tech_notifications_cancel'), {'id': self.queued.pk})
        self.queued.refresh_from_db()
        self.assertEqual(self.queued.status, 'cancelled')
        self.assertEqual(run_outbox(), [])
        self.assertNotIn(f'outbox:{self.queued.pk}', self.keys())
        self.assertIn(f'outbox:{self.queued.pk}', self.keys(include_history=True))
