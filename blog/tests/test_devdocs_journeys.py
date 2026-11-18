"""Пути пользователя (CJM) как данные: схема, привязка к коду, перенос старых деревьев.

Бизнес-смысл: дерево пути — то, по чему разбираем пользовательский опыт. Оно не
должно молча устаревать: каждый экран привязан к реальному URL или к команде бота,
переходы ведут только между существующими экранами, а эмоция — одна из трёх.
"""
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from blog.devdocs import bot, journeys, notifications
from blog.devdocs.surface import url_names

JOURNEYS_DIR = Path(settings.BASE_DIR) / "documentation" / "journeys"


def _tree(**over):
    data = {
        "title": "Волонтёр — сайт", "role": "volunteer", "channel": "web",
        "nodes": [
            {"id": "a", "title": "Вход", "kind": "root", "emo": "ok",
             "anchor": {"url": "login"}},
            {"id": "b", "title": "Кабинет", "kind": "stage", "emo": "wow"},
        ],
        "edges": [{"from": "a", "to": "b", "action": "войти"}],
    }
    data.update(over)
    return data


class ValidateTests(SimpleTestCase):
    def test_valid_tree_has_no_errors(self):
        self.assertEqual(journeys.validate(_tree(), {"login"}), [])

    def test_unknown_url_anchor_is_error(self):
        errs = journeys.validate(_tree(), set())
        self.assertTrue(any("login" in e for e in errs), errs)

    def test_edge_to_missing_node_is_error(self):
        errs = journeys.validate(_tree(edges=[{"from": "a", "to": "zzz"}]), {"login"})
        self.assertTrue(any("zzz" in e for e in errs), errs)

    def test_duplicate_node_id_is_error(self):
        t = _tree()
        t["nodes"].append({"id": "a", "title": "Дубль"})
        self.assertTrue(any("дубл" in e.lower() for e in journeys.validate(t, {"login"})))

    def test_unknown_emotion_is_error(self):
        t = _tree()
        t["nodes"][1]["emo"] = "meh"
        self.assertTrue(any("meh" in e for e in journeys.validate(t, {"login"})))

    def test_unknown_role_and_channel_are_errors(self):
        errs = journeys.validate(_tree(role="alien", channel="fax"), {"login"})
        self.assertEqual(len([e for e in errs if "alien" in e or "fax" in e]), 2)


class SchemaExtensionsTests(SimpleTestCase):
    def test_staff_volunteer_role_and_notifications_channel_are_allowed(self):
        """Волонтёр штаба — роль внутри мероприятия; оповещения — отдельный канал путей."""
        self.assertEqual(journeys.validate(_tree(role="staff_volunteer", channel="notify"), {"login"}), [])


class NavigationTests(SimpleTestCase):
    """Между деревьями можно перемещаться: индекс и меню на каждой странице дерева."""

    def test_build_writes_index_and_cross_tree_menu(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for slug, role, ch in (("volunteer-web", "volunteer", "web"), ("manager-bot", "manager", "bot")):
                (tmp / f"{slug}.json").write_text(json.dumps(_tree(role=role, channel=ch, title=slug)),
                                                  encoding="utf-8")
            journeys.build(tmp)
            index = (tmp / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="volunteer-web.html"', index)
            self.assertIn('href="manager-bot.html"', index)
            page = (tmp / "volunteer-web.html").read_text(encoding="utf-8")
            self.assertIn('href="manager-bot.html"', page)   # меню ведёт и в деревья других ролей
            self.assertIn('href="index.html"', page)


class LegacyConversionTests(SimpleTestCase):
    def test_old_web_tree_moves_edge_emotion_to_target_screen(self):
        old = {"title": "CJM — Менеджер", "subtitle": "s",
               "nodes": [{"id": "r", "kind": "root", "code": "СТАРТ", "title": "Вход", "desc": "дашборд"},
                         {"id": "x", "kind": "leaf", "code": "C1", "title": "Меро"}],
               "edges": [{"from": "r", "to": "x", "emotion": "fuck", "label": "открыть",
                          "why": "долго", "feel": "раздражает", "wow": "сделать быстро"},
                         {"from": "r", "to": "x", "emotion": "ok"}]}
        new = journeys.convert_legacy(old, role="manager", channel="web")
        x = next(n for n in new["nodes"] if n["id"] == "x")
        self.assertEqual(x["emo"], "fuck")          # худшая из входящих
        self.assertIn("долго", x["why"])
        self.assertIn("раздражает", x["why"])
        self.assertEqual(x["fix"], "сделать быстро")
        r = next(n for n in new["nodes"] if n["id"] == "r")
        self.assertEqual(r["screen"], "дашборд")
        self.assertEqual(new["edges"][0]["action"], "открыть")
        self.assertNotIn("emotion", new["edges"][0])

    def test_old_bot_tree_keeps_status_bot_and_note(self):
        old = {"title": "Бот — гость", "nodes": [
            {"id": "s", "kind": "root", "code": "/start", "title": "Старт", "status": "есть",
             "bot": "Привет", "menu": ["Войти"], "note": "первое касание"}], "edges": []}
        n = journeys.convert_legacy(old, role="guest", channel="bot")["nodes"][0]
        self.assertEqual((n["status"], n["bot"], n["menu"], n["note"]),
                         ("есть", "Привет", ["Войти"], "первое касание"))
        self.assertEqual(n["anchor"], {"bot": "/start"})

    def test_web_path_code_becomes_url_anchor(self):
        old = {"title": "t", "nodes": [{"id": "l", "title": "Вход", "code": "/login/"}], "edges": []}
        n = journeys.convert_legacy(old, role="volunteer", channel="web")["nodes"][0]
        self.assertEqual(n["anchor"], {"url": "login"})


class RealJourneysTests(SimpleTestCase):
    """Сторож: все деревья в documentation/journeys валидны против живых URL."""

    def test_all_journeys_are_valid(self):
        files = sorted(JOURNEYS_DIR.glob("*.json"))
        self.assertTrue(files, "нет ни одного дерева в documentation/journeys")
        names, bot_names = url_names(), bot.anchor_names()
        notify_names = {i["name"] for i in notifications.catalog()}
        problems = {f.name: journeys.validate(journeys.load(f), names, bot_names, notify_names) for f in files}
        self.assertEqual({k: v for k, v in problems.items() if v}, {})
