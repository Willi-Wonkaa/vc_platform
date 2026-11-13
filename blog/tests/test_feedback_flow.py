"""Оценка мероприятия после смены (2026-11-13).

Как в жизни: вечером после смены бот просит оценить мероприятие от 1 до 10, человек
видит сообщение только утром — кнопки должны оставаться. Между запросом и ответом
приходят другие сообщения («завтра у тебя смена»), бот может перезапуститься — оценка и
комментарий всё равно должны попасть к нужному мероприятию. На каждое мероприятие —
один запрос, даже если человек был на нескольких его сменах.
"""
from types import SimpleNamespace

from asgiref.sync import async_to_sync
from django.test import TestCase
from django.utils import timezone

from blog.models import EventFeedback, Participation, PendingButtonRemoval
from tg_bot import notifier, services
from . import factories as f


class FakeBot:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat_id, text, reply_markup=None, **kwargs):
        self.sent.append((chat_id, text, reply_markup))
        return SimpleNamespace(chat=SimpleNamespace(id=chat_id), message_id=len(self.sent))


class FeedbackRequestTests(TestCase):
    def setUp(self):
        self.user = f.make_user(telegram_id='700001')
        self.event = f.make_event(title='Марафон')
        self.sat = f.make_shift(self.event, days_from_now=-2)
        self.sun = f.make_shift(self.event, days_from_now=-1)
        f.make_participation(self.user, self.sat)
        f.make_participation(self.user, self.sun)

    def run_notifier(self):
        bot = FakeBot()
        async_to_sync(notifier._process_feedback_requests)(bot)
        return bot.sent

    def test_one_request_per_event_with_numbers_1_to_10_and_buttons_do_not_expire(self):
        sent = self.run_notifier()
        self.assertEqual(len(sent), 1)
        chat_id, text, markup = sent[0]
        self.assertIn('Марафон', text)
        labels = [b.text for row in markup.inline_keyboard for b in row]
        self.assertEqual(labels, [str(i) for i in range(1, 11)])
        self.assertFalse(PendingButtonRemoval.objects.exists())
        self.assertFalse(Participation.objects.filter(feedback_requested_at__isnull=True).exists())
        self.assertEqual(self.run_notifier(), [])

    def test_not_asked_again_if_already_rated(self):
        services.submit_feedback(self.user.id, self.event.id, 9)
        self.assertEqual(self.run_notifier(), [])

    def test_each_event_is_asked(self):
        other = f.make_event(title='Ночной забег')
        f.make_participation(self.user, f.make_shift(other, days_from_now=-1))
        texts = [text for _, text, _ in self.run_notifier()]
        self.assertEqual(len(texts), 2)
        self.assertTrue(any('Ночной забег' in t for t in texts))


class FeedbackCommentTests(TestCase):
    """Комментарий привязан к своей оценке и переживает перезапуск бота (хранится в БД)."""

    def setUp(self):
        self.user = f.make_user(telegram_id='700002')
        self.first = f.make_event(title='Первое')
        self.second = f.make_event(title='Второе')

    def rate(self, event, rating):
        feedback, error = services.submit_feedback(self.user.id, event.id, rating)
        self.assertIsNone(error)
        return feedback

    def test_comment_goes_to_the_feedback_whose_button_was_pressed(self):
        first, second = self.rate(self.first, 8), self.rate(self.second, 10)
        self.assertTrue(services.request_feedback_comment(self.user.id, first.id))
        saved = services.save_pending_feedback_comment(self.user.id, 'Было здорово, но холодно')
        self.assertEqual(saved.pk, first.pk)
        first.refresh_from_db(); second.refresh_from_db()
        self.assertEqual(first.comment, 'Было здорово, но холодно')
        self.assertIsNone(second.comment)
        self.assertIsNone(services.save_pending_feedback_comment(self.user.id, 'ещё текст'))

    def test_cannot_comment_someone_elses_feedback(self):
        feedback = self.rate(self.first, 7)
        stranger = f.make_user(telegram_id='700003')
        self.assertFalse(services.request_feedback_comment(stranger.id, feedback.id))
        self.assertIsNone(services.save_pending_feedback_comment(stranger.id, 'чужой'))

    def test_comment_request_expires_after_a_few_days(self):
        feedback = self.rate(self.first, 7)
        services.request_feedback_comment(self.user.id, feedback.id)
        EventFeedback.objects.filter(pk=feedback.pk).update(
            comment_requested_at=timezone.now() - timezone.timedelta(days=4))
        self.assertIsNone(services.save_pending_feedback_comment(self.user.id, 'поздно'))

    def test_without_request_text_is_not_a_comment(self):
        self.rate(self.first, 7)
        self.assertIsNone(services.save_pending_feedback_comment(self.user.id, '/start'))
