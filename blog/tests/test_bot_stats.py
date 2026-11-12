"""/stats в боте: без «может добавиться ~N ч»; есть активные заявки, достижения и дата регистрации."""
from django.test import TestCase

from tg_bot import services
from tg_bot.handlers.volunteer import stats_text
from . import factories as f


class BotStatsTests(TestCase):
    def test_stats_has_applications_achievements_and_registration_date(self):
        user = f.make_user()
        event = f.make_event()
        f.make_application(event, user=user, status='new', shifts=[f.make_shift(event)])
        stats = services.user_stats(user.id)
        self.assertEqual(stats['active_applications'], 1)
        self.assertIn('achievements', stats)
        text = stats_text(stats)
        self.assertIn('Активных заявок: 1', text)
        self.assertIn('Достижений:', text)
        from django.utils import timezone
        self.assertIn(timezone.localtime(user.created_at).strftime('%d.%m.%Y'), text)
        self.assertNotIn('может добавиться', text)
