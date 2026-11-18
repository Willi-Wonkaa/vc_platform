"""Бот как поверхность поведения: команды, кнопки меню и колбэки извлекаются из хендлеров.

Бизнес-смысл: деревья путей в боте ссылаются на команды и кнопки (`anchor.bot`).
Если команду переименовали или убрали, дерево не должно молча врать — тест падает.
У каждой команды и кнопки меню есть паспорт (`documentation/bot/*.md`): хендлер,
тексты, куда ведут кнопки, проверки доступа.
"""
from django.test import SimpleTestCase

from blog.devdocs import bot, journeys


class BotSurfaceTests(SimpleTestCase):
    def setUp(self):
        self.entries = {e["trigger"]: e for e in bot.entries()}

    def test_commands_are_extracted_with_handler(self):
        self.assertIn("/events", self.entries)
        self.assertIn("/start", self.entries)
        e = self.entries["/events"]
        self.assertTrue(e["file"].startswith("tg_bot/handlers/"))
        self.assertTrue(e["handler"])

    def test_callback_prefixes_are_extracted(self):
        self.assertIn("cb:apply:", self.entries)

    def test_menu_buttons_are_extracted_by_constant(self):
        self.assertIn("btn:HELP_BUTTON", self.entries)

    def test_anchor_validation_knows_bot_triggers(self):
        names = bot.anchor_names()
        tree = {"title": "t", "role": "volunteer", "channel": "bot",
                "nodes": [{"id": "a", "title": "x", "anchor": {"bot": "/nope_command"}},
                          {"id": "b", "title": "y", "anchor": {"bot": "/events"}},
                          {"id": "c", "title": "z", "anchor": {"bot": "cb:apply:"}}],
                "edges": []}
        errs = journeys.validate(tree, set(), names)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn("/nope_command", errs[0])


class NotifyAnchorTests(SimpleTestCase):
    def test_notify_anchor_is_checked_against_catalog(self):
        tree = {"title": "t", "role": "volunteer", "channel": "notify",
                "nodes": [{"id": "a", "title": "x", "anchor": {"notify": "notify_application_status"}},
                          {"id": "b", "title": "y", "anchor": {"notify": "no_such_notification"}}],
                "edges": []}
        errs = journeys.validate(tree, set(), notify_names={"notify_application_status"})
        self.assertEqual(len(errs), 1, errs)
        self.assertIn("no_such_notification", errs[0])
