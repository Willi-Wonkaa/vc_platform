"""Ник в Telegram везде показывается одинаково: `@ник`, кликабельно — сразу в чат.

REQ-UI-001. Бизнес-смысл: тимлид или менеджер видит ник в таблице и одним кликом
пишет человеку. Раньше где-то был `@`, где-то нет, а ссылки почти нигде не было.
"""
from django.template import Context, Template
from django.test import SimpleTestCase

from blog.services.formatting import tg_handle, tg_username


class FormatterTests(SimpleTestCase):
    def test_normalizes_any_input(self):
        for raw in ("ivan", "@ivan", " @ivan ", "https://t.me/ivan", "t.me/ivan", "@@ivan"):
            self.assertEqual(tg_username(raw), "ivan", raw)
            self.assertEqual(tg_handle(raw), "@ivan", raw)

    def test_empty_values(self):
        for raw in (None, "", "  ", "@"):
            self.assertEqual(tg_handle(raw), "")


class TemplateFilterTests(SimpleTestCase):
    def render(self, value, tpl="{% load custom_tags %}{{ v|tg_link }}"):
        return Template(tpl).render(Context({"v": value}))

    def test_link_to_chat_with_at(self):
        html = self.render("ivan_p")
        self.assertIn('href="https://t.me/ivan_p"', html)
        self.assertIn(">@ivan_p<", html)
        self.assertIn('target="_blank"', html)

    def test_empty_shows_dash(self):
        self.assertEqual(self.render(None).strip(), "—")

    def test_escapes_html(self):
        self.assertNotIn("<script", self.render("<script>"))
