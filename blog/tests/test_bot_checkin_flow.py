"""Отметка через бота — что реально видят люди в Telegram (поддельный бот)."""
from types import SimpleNamespace

from asgiref.sync import async_to_sync

from tg_bot import checkin_sync
from tg_bot.services import checkin as svc
from . import factories as f
from .test_bot_checkin import CheckinBase, at, now_is


class FakeBot:
    def __init__(self):
        self.sent, self.edits, self.deleted = [], [], []

    async def send_message(self, chat_id, text, reply_markup=None, **kwargs):
        self.sent.append((str(chat_id), text, reply_markup))
        return SimpleNamespace(message_id=1000 + len(self.sent))

    async def edit_message_text(self, text, chat_id=None, message_id=None, reply_markup=None, **kwargs):
        self.edits.append((str(chat_id), message_id, text, reply_markup))

    async def delete_message(self, chat_id, message_id):
        self.deleted.append((str(chat_id), message_id))


def labels(markup):
    return [b.text for row in markup.inline_keyboard for b in row] if markup else []


class CheckinFlowTests(CheckinBase):
    def test_request_reaches_lead_and_hq_then_both_cards_close(self):
        bot = FakeBot()
        with now_is(at(10)):
            result = svc.volunteer_checkin(111)
        self.assertIn('запрос отправлен', result['text'])
        async_to_sync(checkin_sync.deliver_request)(bot, result)
        self.assertEqual({c for c, _, _ in bot.sent}, {'222', '333'})
        card = dict((c, (t, m)) for c, t, m in bot.sent)
        self.assertIn('Иванова Мария', card['222'][0])
        self.assertIn('Футболка: M', card['222'][0])
        self.assertIn('Волонтёр выдачи', card['222'][0])
        self.assertNotIn('🔕 Не присылать мне запросы', labels(card['222'][1]))
        self.assertIn('🔕 Не присылать мне запросы', labels(card['333'][1]))

        with now_is(at(10)):
            self.assertEqual(svc.decide(333, result['request_id'], True), 'ok')
        async_to_sync(checkin_sync.sync_requests)(bot)
        self.assertEqual(len(bot.edits), 2)
        self.assertTrue(all('Подтвердил(а)' in t and m is None for _, _, t, m in bot.edits))
        self.assertIn(('111', '✅ «Пришёл(ла)» — подтверждено.', None), bot.sent)
        async_to_sync(checkin_sync.sync_requests)(bot)
        self.assertEqual(len(bot.edits), 2, 'повторно не переписываем')

    def test_too_early_message(self):
        with now_is(at(9)):
            text = svc.volunteer_checkin(111)['text']
        self.assertIn('Рано', text)
        self.assertIn('за 30 мин', text)


class RollCallFlowTests(CheckinBase):
    def setUp(self):
        super().setUp()
        self.second = f.make_user(last_name='Абрамов', first_name='Пётр')
        f.make_application(self.position, user=self.second, status='approved', shifts=[self.shift])
        f.make_participation(self.second, self.shift, status='pending', hours=0)

    def test_marked_volunteer_moves_under_separator(self):
        bot = FakeBot()
        rc_id = svc.start_roll_call(222, self.shift.pk, 222)
        async_to_sync(checkin_sync.send_roll_call)(bot, rc_id)
        self.assertIn('Всего: <b>2</b>', bot.sent[0][1])
        self.assertEqual([t for _, t, _ in bot.sent[1:]], ['Абрамов Пётр', 'Иванова Мария'])
        self.assertEqual(labels(bot.sent[1][2]), ['✅ Пришёл', '❌ Не пришёл', '🟡 Ув. прич.'])

        from blog.models import RollCallEntry
        entry = RollCallEntry.objects.get(roll_call_id=rc_id, user=self.second)
        old_message = entry.message_id
        self.assertEqual(svc.roll_call_mark(222, entry.pk, 'attended'), rc_id)
        async_to_sync(checkin_sync.sync_roll_call)(bot, rc_id)
        self.assertIn(('222', old_message), bot.deleted)
        self.assertEqual([t for _, t, _ in bot.sent[-2:]], ['——— отмеченные волонтёры 1/2 ———', '✅ Абрамов Пётр'])
        self.assertTrue(any('пришли: <b>1</b>' in t for _, _, t, _ in bot.edits))

        async_to_sync(checkin_sync.sync_roll_call)(bot, rc_id)
        self.assertEqual(len(bot.deleted), 1, 'без изменений чат не трогаем')

    def test_stranger_cannot_mark(self):
        rc_id = svc.start_roll_call(222, self.shift.pk, 222)
        from blog.models import RollCallEntry
        entry = RollCallEntry.objects.filter(roll_call_id=rc_id).first()
        self.assertEqual(svc.roll_call_mark(333, entry.pk, 'attended'), 'forbidden')

    def test_star_for_arrived_volunteer(self):
        from blog.models import RollCallEntry, UserComment, VolunteerStar
        bot = FakeBot()
        rc_id = svc.start_roll_call(222, self.shift.pk, 222)
        async_to_sync(checkin_sync.send_roll_call)(bot, rc_id)
        entry = RollCallEntry.objects.get(roll_call_id=rc_id, user=self.second)
        svc.roll_call_mark(222, entry.pk, 'attended')
        async_to_sync(checkin_sync.sync_roll_call)(bot, rc_id)
        self.assertEqual(labels(bot.sent[-1][2]), ['⭐ Крутышка'])
        result = svc.roll_call_star(222, entry.pk)
        self.assertEqual((result['starred'], result['text']), (True, '✅ Абрамов Пётр ⭐'))
        self.assertTrue(VolunteerStar.objects.filter(user=self.second, shift=self.shift).exists())
        self.assertTrue(UserComment.objects.filter(target_user=self.second, source='star').exists())
        self.assertEqual(svc.roll_call_star(333, entry.pk), 'forbidden')
