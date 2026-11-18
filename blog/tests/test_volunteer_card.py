"""Сводка о волонтёре для тимлида: всё, что нужно для решения по заявке.

REQ-TL-001. Бизнес-смысл: тимлид в боте решает, брать ли человека. Раньше он видел только
имя и контакты. Теперь — статус (активен / блэклист), риск неявки (churn), звёзды, опыт
(мероприятия, смены, часы — всего и за сезон), неявки без предупреждения, внешний опыт и
последние мероприятия. Короткая строка — в карточке заявки, полная сводка — по кнопке «Профиль».
"""
from datetime import date

from django.test import TestCase

from blog.models import EventGroup, ExternalExperience
from blog.services.stats import recalc_user_aggregates
from blog.services.volunteer_card import volunteer_summary
from tg_bot.handlers.team_leader import summary_line, summary_block
from . import factories as f


class VolunteerSummaryTests(TestCase):
    """REQ-TL-001."""

    def setUp(self):
        f.make_season(days_ago_start=30, days_ahead_end=60)
        self.user = f.make_user(churn_score=1.5)
        race = EventGroup.objects.create(title="Осенний забег")
        pos = f.make_event(event_group=race)
        f.make_participation(self.user, f.make_shift(pos, days_from_now=-2), hours=5)
        f.make_participation(self.user, f.make_shift(pos, days_from_now=-1), hours=3)
        f.make_participation(self.user, f.make_shift(f.make_event(), days_from_now=-3),
                             status="absent_unexcused", hours=0)
        ExternalExperience.objects.create(user=self.user, title="Марафон", date=date(2025, 5, 1))
        recalc_user_aggregates(self.user)
        self.user.refresh_from_db()

    def test_summary_has_decision_data(self):
        s = volunteer_summary(self.user)
        self.assertEqual(s["status"], "Активен")
        self.assertEqual(s["churn"], 1.5)
        self.assertEqual((s["events_total"], s["shifts_total"]), (1, 2))
        self.assertEqual(s["hours_total"], 8)
        self.assertEqual(s["no_shows"], 1)
        self.assertEqual(s["external_count"], 1)
        self.assertIn("Осенний забег", s["recent_events"])
        self.assertIn("stars", s)

    def test_bot_short_line_and_full_block(self):
        s = volunteer_summary(self.user)
        line = summary_line(s)
        self.assertIn("1 меро", line)
        self.assertIn("2 смен", line)
        self.assertIn("8 ч", line)
        block = summary_block(s)
        for part in ("Активен", "Неявок без предупреждения: 1", "Марафон", "Осенний забег"):
            self.assertIn(part, block)

    def test_blacklisted_is_visible(self):
        self.user.status = "blacklisted"
        self.assertIn("блэклист", summary_line(volunteer_summary(self.user)).lower())


class NewApplicationNotificationTests(TestCase):
    """REQ-TL-001: в уведомлении тимлиду о новой заявке сразу виден опыт человека."""

    def test_new_application_notification_contains_experience(self):
        from blog.models import BotOutbox
        from blog.services.notifications import notify_application_submitted
        event = f.make_event()
        f.assign_team_leader(event, f.make_team_leader())
        volunteer = f.make_user()
        app = f.make_application(event, user=volunteer, shifts=[f.make_shift(event)])
        notify_application_submitted(app)
        texts = list(BotOutbox.objects.values_list("text", flat=True))
        self.assertTrue(texts)
        self.assertTrue(all("смен" in t and "⭐" in t for t in texts), texts)
