"""Матрица доступа «экран × роль» — что реально видит каждый уровень пользователей.

Бизнес-смысл: «возможности каждого уровня пользователей» нельзя держать вручную —
устареют при первой правке декоратора. Здесь матрица **измеряется**: каждый экран
открывается тест-клиентом от лица пользователя каждой роли, ответ записывается.
Результат — documentation/generated/access-matrix.md (snapshot).

Изменился доступ — тест падает и показывает разницу. Если изменение задумано:

    DOCS_UPDATE=1 python manage.py test blog.tests.test_access_matrix

и закоммить обновлённый файл (diff покажет, кто что получил или потерял).
"""
import difflib
import os
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase, override_settings
from django.urls import reverse

from blog.devdocs import pages
from blog.models import EventGroup
from . import factories as f

SNAPSHOT = Path(settings.BASE_DIR) / "documentation" / "generated" / "access-matrix.md"
TECH_ID = "777000777"

ROLES = (  # (ключ, заголовок колонки)
    ("guest", "Гость"),
    ("incomplete", "Волонтёр без профиля"),
    ("volunteer", "Волонтёр"),
    ("tl_foreign", "Тимлид (чужое меро)"),
    ("tl_own", "Тимлид (своё меро)"),
    ("manager", "Менеджер"),
    ("tech_admin", "Техадмин"),
)
LEGEND = {"ok": "✅", "login": "🔒", "redirect": "↪", "deny": "⛔", "error": "💥", "skip": "·"}


def _cell(response):
    code = response.status_code
    if code == 200:
        return "ok"
    if code in (301, 302):
        return "login" if "/login" in response.get("Location", "") else "redirect"
    if code in (403, 404, 405):
        return "deny"
    return "error"


@override_settings(ANALYTICS_ADMIN_TG_IDS=[TECH_ID])
class AccessMatrixTests(TestCase):
    maxDiff = None
    databases = {"default", "archive"}  # «Удалённые аккаунты» читают архивную БД

    @classmethod
    def setUpTestData(cls):
        group = EventGroup.objects.create(title="Тестовый забег")
        cls.event = f.make_event(event_group=group)
        cls.shift = f.make_shift(cls.event)
        cls.target = f.make_user()  # волонтёр, чей профиль/заявку открывают
        cls.application = f.make_application(cls.event, user=cls.target, shifts=[cls.shift])
        cls.participation = f.make_participation(cls.target, cls.shift)
        cls.users = {
            "incomplete": f.make_user(phone="", telegram_username=""),
            "volunteer": f.make_user(),
            "tl_foreign": f.make_team_leader(),
            "tl_own": f.make_team_leader(),
            "manager": f.make_manager(),
            "tech_admin": f.make_user(telegram_id=TECH_ID),
        }
        f.assign_team_leader(cls.event, cls.users["tl_own"])
        cls.kwargs = {
            "event_id": cls.event.id, "user_id": cls.target.id, "group_id": group.id,
            "application_id": cls.application.id, "shift_id": cls.shift.id,
            "participation_id": cls.participation.id, "location_id": f.make_location().id,
            "org_id": f.make_organization().id, "organizer_id": f.make_organizer().id,
            "category_id": f.make_category().id, "requirement_id": f.make_requirement().id,
            "const_id": f.make_const("access_matrix_probe", "1").id,
        }

    _rows = None  # обход всех экранов дорогой (~10 с) — один раз на класс, общий для тестов

    def _measure(self):
        if AccessMatrixTests._rows is not None:
            return AccessMatrixTests._rows
        rows = []
        for s in pages.screens():
            names = re.findall(r"<(?:\w+:)?(\w+)>", s["route"])
            if any(n not in self.kwargs for n in names):
                rows.append((s["name"], s["route"], ["skip"] * len(ROLES)))
                continue
            url = reverse(s["name"], kwargs={n: self.kwargs[n] for n in names})
            cells = []
            for key, _ in ROLES:
                self.client.logout()
                if key != "guest":
                    self.client.force_login(self.users[key])
                try:
                    cells.append(_cell(self.client.get(url)))
                except Exception:  # noqa: BLE001 — падение экрана тоже факт для матрицы
                    cells.append("error")
            rows.append((s["name"], s["route"], cells))
        AccessMatrixTests._rows = rows
        return rows

    def _render(self, rows):
        head = "| Экран | " + " | ".join(t for _, t in ROLES) + " |"
        lines = [
            "# Матрица доступа «экран × роль»", "",
            "<!-- СГЕНЕРИРОВАНО blog/tests/test_access_matrix.py — не редактировать. "
            "Обновить: DOCS_UPDATE=1 python manage.py test blog.tests.test_access_matrix -->", "",
            "Измерено тест-клиентом: каждый экран открыт от лица пользователя каждой роли.",
            "✅ открывается · 🔒 просит войти · ↪ перенаправляет (например, на заполнение профиля) · "
            "⛔ запрещено (403/404) · 💥 ошибка сервера · · не проверено (нужен объект, которого нет в фикстуре).", "",
            "Объекты в адресах (заявка, профиль, участие) принадлежат **другому** волонтёру, "
            "поэтому «Волонтёр» здесь — посторонний, а не владелец. Тимлид «своего меро» назначен "
            "на мероприятие из адреса.", "",
            "Роль «волонтёр штаба» в коде пока не существует — колонка появится вместе с ней.", "",
            head, "|---|" + "---|" * len(ROLES)]
        for name, route, cells in rows:
            link = f"[`{name}`](../pages/{name.replace(':', '.')}.md)"
            lines.append(f"| {link} `{route}` | " + " | ".join(LEGEND[c] for c in cells) + " |")
        return "\n".join(lines) + "\n"

    def test_matrix_matches_snapshot(self):
        text = self._render(self._measure())
        if os.environ.get("DOCS_UPDATE"):
            SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
            SNAPSHOT.write_text(text, encoding="utf-8")
        old = SNAPSHOT.read_text(encoding="utf-8") if SNAPSHOT.exists() else ""
        if old != text:
            diff = "\n".join(difflib.unified_diff(old.splitlines(), text.splitlines(), lineterm="", n=0))
            self.fail("Доступ к экранам изменился. Если так задумано — "
                      "DOCS_UPDATE=1 python manage.py test blog.tests.test_access_matrix\n" + diff[:4000])

    def test_no_screen_crashes_for_any_role(self):
        """Экран может быть запрещён роли, но не должен падать с 500."""
        crashed = [(n, ROLES[i][0]) for n, _, cells in self._measure()  # тот же обход, что для снимка
                   for i, c in enumerate(cells) if c == "error"]
        self.assertEqual(crashed, [])
