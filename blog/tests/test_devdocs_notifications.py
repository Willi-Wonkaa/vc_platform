"""Каталог оповещений: всё, что система сама присылает пользователю, найдено в коде.

Бизнес-смысл: оповещения — отдельный путь пользователя (канал `notify` в CJM). Чтобы
разбирать его, нужен полный список: что приходит, кому, с каким текстом и что это вызывает.
Список собирается из кода, поэтому новое оповещение не может остаться незамеченным.
"""
from django.test import SimpleTestCase

from blog.devdocs import notifications


class CatalogTests(SimpleTestCase):
    def setUp(self):
        self.items = {i["name"]: i for i in notifications.catalog()}

    def test_application_status_notification_is_found_with_trigger(self):
        item = self.items["notify_application_status"]
        self.assertEqual(item["file"], "blog/services/notifications.py")
        self.assertTrue(item["triggers"], "должно быть известно, откуда вызывается")

    def test_reminders_and_birthdays_are_included(self):
        files = {i["file"] for i in self.items.values()}
        self.assertIn("blog/services/shift_reminders.py", files)
        self.assertIn("blog/services/birthdays.py", files)

    def test_low_level_sinks_are_not_listed_as_notifications(self):
        for sink in ("enqueue", "notify_user", "create_outbox"):
            self.assertNotIn(sink, self.items)

    def test_text_sample_is_extracted(self):
        self.assertTrue(any(i["sample"] for i in self.items.values()))
