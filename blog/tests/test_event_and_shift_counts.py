"""Мероприятия и смены за сезон и за всё время — раздельно.

REQ-STAT-001. Бизнес-смысл: человек отработал 3 смены на одном забеге — это 1 мероприятие
и 3 смены. Раньше «мероприятий» показывалось 3 (считались участия, то есть смены).
Мероприятие — верхний уровень (EventGroup); позиция без мероприятия считается отдельным.
"""
from django.test import TestCase

from blog.models import EventGroup
from blog.services.stats import recalc_user_aggregates
from . import factories as f


class EventAndShiftCountsTests(TestCase):
    """REQ-STAT-001."""

    def setUp(self):
        f.make_season(days_ago_start=30, days_ahead_end=60)
        self.user = f.make_user()
        race = EventGroup.objects.create(title="Забег")
        water, finish = f.make_event(event_group=race), f.make_event(event_group=race)
        for pos, d in ((water, 1), (water, 2), (finish, 3)):  # 3 смены на одном мероприятии, 2 позиции
            f.make_participation(self.user, f.make_shift(pos, days_from_now=-d))
        lone = f.make_event()  # позиция без мероприятия
        f.make_participation(self.user, f.make_shift(lone, days_from_now=-4))
        f.make_participation(self.user, f.make_shift(lone, days_from_now=-5), status="pending")  # не был

    def test_events_are_distinct_event_groups_and_shifts_are_attended_participations(self):
        recalc_user_aggregates(self.user)
        self.user.refresh_from_db()
        self.assertEqual(self.user.total_event_count, 2)
        self.assertEqual(self.user.total_shift_count, 4)
        self.assertEqual(self.user.season_event_count, 2)
        self.assertEqual(self.user.season_shift_count, 4)
