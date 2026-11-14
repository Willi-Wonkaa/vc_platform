"""Храповик архитектурных правил (CLAUDE.md, правила 2 и 3).

Фиксирует текущий уровень нарушений по файлам; новые нарушения валят тест.
Если убрал нарушение — уменьши число в BASELINE (тест подскажет). Повышать
базу нельзя: вынеси ORM в data_base/data_controller, поведение — в static/blog/js.
"""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

BASE = Path(settings.BASE_DIR)

ORM_DIRS = ("blog/views", "blog/services", "tg_bot/handlers", "tg_bot/services")
ORM_RE = re.compile(r"\.objects\b")
ORM_BASELINE = {
    "blog/services/achievements.py": 1,
    "blog/services/event_archive.py": 2,
    "blog/services/experience.py": 1,
    "blog/services/position_pool.py": 13,
    "blog/services/reports.py": 1,
    "blog/services/stats_cards.py": 2,
}

# Инлайновый <script> без src (JSON-данные разрешены).
SCRIPT_RE = re.compile(
    r"<script(?![^>]*\bsrc=)(?![^>]*application/(?:ld\+)?json)[^>]*>", re.I)
SCRIPT_BASELINE = {
    "blog/templates/blog/analytics_dashboard.html": 1,
    "blog/templates/blog/base.html": 2,
    "blog/templates/blog/partials/_report_dashboard.html": 1,
    "blog/templates/blog/partials/_table_search.html": 1,
    "blog/templates/blog/register.html": 1,
    "blog/templates/blog/report_period.html": 1,
    "blog/templates/blog/settings.html": 2,
    "blog/templates/blog/webapp_entry.html": 1,
    "blog/templates/demo/cabinet.html": 1,
    "blog/templates/demo/fest.html": 1,
    "blog/templates/demo/market.html": 1,
    "blog/templates/demo/organizer.html": 1,
    "blog/templates/demo/overview.html": 1,
}


def _counts(paths, regex):
    out = {}
    for p in paths:
        n = len(regex.findall(p.read_text(encoding="utf-8")))
        if n:
            out[p.relative_to(BASE).as_posix()] = n
    return out


class ArchitectureGuardTests(SimpleTestCase):
    def _check(self, actual, baseline, hint):
        grew = {f: (n, baseline.get(f, 0)) for f, n in actual.items() if n > baseline.get(f, 0)}
        self.assertFalse(grew, f"{hint}: файл → (сейчас, база) {grew}")
        shrank = {f: (actual.get(f, 0), n) for f, n in baseline.items() if actual.get(f, 0) < n}
        self.assertFalse(shrank, f"Нарушений стало меньше — уменьши BASELINE: {shrank}")

    def test_no_new_direct_orm(self):
        files = [p for d in ORM_DIRS for p in (BASE / d).rglob("*.py")]
        self._check(_counts(files, ORM_RE), ORM_BASELINE,
                    "Новый Model.objects вне data_controller (правило 2)")

    def test_no_new_inline_scripts(self):
        files = list((BASE / "blog/templates").rglob("*.html"))
        self._check(_counts(files, SCRIPT_RE), SCRIPT_BASELINE,
                    "Новый инлайновый <script> в шаблоне (правило 3) — вынеси в static/blog/js")
