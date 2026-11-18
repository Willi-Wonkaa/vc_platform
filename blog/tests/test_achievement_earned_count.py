"""Число достижений в профиле совпадает со страницей «Мои достижения».

REQ-ACH-002. Жалоба: «в профиле 31, а в "Мои достижения" — 27; вручную — 27».
Профиль считал строки выдачи (включая выключенные достижения и ступени серий, которых уже
нет), а страница — карточки. Теперь оба места и /stats в боте считают одинаково — как страница.
"""
from django.test import TestCase
from django.urls import reverse

from blog.models import AchievementDefinition, UserAchievement
from blog.services.achievements import earned_achievements_count
from . import factories as f


class EarnedCountTests(TestCase):
    """REQ-ACH-002."""

    def setUp(self):
        self.user = f.make_user()
        live = AchievementDefinition.objects.create(code="live", kind="single", title="Живое")
        off = AchievementDefinition.objects.create(code="off", kind="single", title="Выключенное", is_active=False)
        series = AchievementDefinition.objects.create(code="hours", kind="series", title="Часы",
                                                series_steps=[{'value': 10, 'label': '10 ч'}, {'value': 50, 'label': '50 ч'}])
        for d, v in ((live, None), (off, None), (series, 10), (series, 999)):  # 999 — ступени больше нет
            UserAchievement.objects.create(user=self.user, achievement=d, series_value=v)

    def test_count_matches_achievements_page(self):
        self.assertEqual(earned_achievements_count(self.user), 2)  # «Живое» + ступень 10 ч
        self.client.force_login(self.user)
        page = self.client.get(reverse("profile_achievements", args=[self.user.id]))
        self.assertEqual(page.context["earned_count"], 2)
        profile = self.client.get(reverse("profile_detail", args=[self.user.id]))
        self.assertEqual(profile.context["achievement_earned_count"], 2)
