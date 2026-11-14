"""Сезон = календарный год (решение пользователя 2026-11-14): 1 января — 31 декабря.

Смена года происходит сама (цикл бота раз в минуту): прошлый сезон закрывается обычным
close_season (снимок churn, обнуление сезонных счётчиков), открывается новый год.
"""
import datetime
from unittest import mock

from django.test import TestCase

from blog.models import Season
from blog.services import stats
from . import factories as f


def on(day):
    return mock.patch('blog.services.stats.timezone.localdate', return_value=day)


class CalendarSeasonTests(TestCase):
    def test_creates_current_year_when_none(self):
        with on(datetime.date(2026, 11, 14)):
            season = stats.ensure_calendar_season()
        self.assertEqual((season.start_season, season.end_season),
                         (datetime.date(2026, 1, 1), datetime.date(2026, 12, 31)))

    def test_idempotent_inside_year(self):
        with on(datetime.date(2026, 3, 1)):
            stats.ensure_calendar_season()
            stats.ensure_calendar_season()
        self.assertEqual(Season.objects.count(), 1)

    def test_new_year_closes_old_and_resets_counters(self):
        user = f.make_user()
        with on(datetime.date(2026, 12, 31)):
            old = stats.ensure_calendar_season()
        user.season_hours, user.season_event_count = 12, 3
        user.save(update_fields=['season_hours', 'season_event_count'])
        with on(datetime.date(2027, 1, 1)):
            new = stats.ensure_calendar_season()
        old.refresh_from_db()
        user.refresh_from_db()
        self.assertEqual(old.end_season, datetime.date(2026, 12, 31))
        self.assertEqual((new.start_season, new.end_season),
                         (datetime.date(2027, 1, 1), datetime.date(2027, 12, 31)))
        self.assertEqual((user.season_hours, user.season_event_count), (0, 0))

    def test_close_season_opens_next_calendar_year_not_open_ended(self):
        season = Season.objects.create(start_season=datetime.date(2026, 1, 1), end_season=datetime.date(2026, 12, 31))
        with on(datetime.date(2027, 1, 2)):
            nxt = stats.close_season(season)
        self.assertEqual((nxt.start_season, nxt.end_season),
                         (datetime.date(2027, 1, 1), datetime.date(2027, 12, 31)))
