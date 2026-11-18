"""Достижения считают забеги (мероприятия), а не позиции.

REQ-ACH-001. Бизнес-смысл: человек был на одном забеге на двух позициях («Вода» и «Финиш»)
одной категории и одной организации — это **один** забег. Раньше серии по категории,
по организации и «лояльность» засчитывали два и выдавали достижение раньше времени.
"""
from django.test import TestCase

from blog.models import EventCategoryMap, EventGroup
from blog.services import achievements as ach
from . import factories as f


class RaceCountsTests(TestCase):
    """REQ-ACH-001."""

    def setUp(self):
        self.user = f.make_user()
        self.cat = f.make_category()
        self.org = f.make_organization()
        race = EventGroup.objects.create(title="Забег")
        for d in (1, 2):
            pos = f.make_event(event_group=race, organization=self.org)
            EventCategoryMap.objects.create(event=pos, category=self.cat)
            f.make_participation(self.user, f.make_shift(pos, days_from_now=-d))

    def test_category_series_counts_races(self):
        self.assertEqual(ach.ev_category_count(self.user, self.cat.id), 1)

    def test_organization_series_counts_races(self):
        self.assertEqual(ach.ev_organization_count(self.user, self.org.id), 1)

    def test_org_loyalty_counts_races(self):
        self.assertEqual(ach.ev_org_loyalty(self.user), 1)

    def test_second_race_counts(self):
        pos = f.make_event(event_group=EventGroup.objects.create(title="Другой"), organization=self.org)
        EventCategoryMap.objects.create(event=pos, category=self.cat)
        f.make_participation(self.user, f.make_shift(pos, days_from_now=-3))
        self.assertEqual(ach.ev_category_count(self.user, self.cat.id), 2)
        self.assertEqual(ach.ev_org_loyalty(self.user), 2)
