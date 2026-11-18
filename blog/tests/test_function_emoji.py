"""Эмодзи у функций — только в выпадающем списке формы позиции.

REQ-EVT-001. Решение владельца: эмодзи нужны ТОЛЬКО чтобы быстрее находить функцию в
огромном списке при создании/редактировании позиции. Во всех остальных местах (название
функции, позиции, таблицы, бот) эмодзи нет. Эмодзи — просто текст, задаётся в карточке функции.
"""
from django.test import TestCase

from blog.forms import CategoryForm, EventForm
from blog.models import EventCategory
from . import factories as f


class FunctionEmojiTests(TestCase):
    """REQ-EVT-001."""

    def setUp(self):
        self.fn = EventCategory.objects.create(name="Штаб", kind="function", emoji="💻")

    def test_emoji_is_shown_in_position_form_dropdown(self):
        form = EventForm(assigned_by=f.make_manager())
        labels = [label for _, label, _ in form.function_own + form.function_rest]
        self.assertIn("💻 Штаб", labels)

    def test_name_stays_clean(self):
        self.assertEqual(self.fn.name, "Штаб")
        self.assertEqual(str(self.fn), "Штаб")

    def test_emoji_is_editable_in_function_card(self):
        form = CategoryForm(data={"name": "Штаб", "emoji": "🧭"}, instance=self.fn)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().emoji, "🧭")
