"""Рассылка «часы на Добро.ру выставлены».

REQ-NTF-001. Когда менеджер отмечает по мероприятию «часы на Добро.ру выставлены», каждому,
кто был на смене, один раз приходит сообщение в бот:
- указан ID Добро.ру → сообщение со ссылкой на его профиль на Добро.ру;
- ID не указан и не отмечено «нет аккаунта» → просьба заполнить профиль;
- отмечено «нет аккаунта на Добро.ру» → ничего не шлём.
Повторное переключение галочки не дублирует сообщения.
"""
from django.test import TestCase

from blog.models import BotOutbox
from blog.services.dobro import set_hours_logged
from . import factories as f


class DobroHoursNoticeTests(TestCase):
    """REQ-NTF-001."""

    def setUp(self):
        self.manager = f.make_manager()
        self.event = f.make_event(event_status="finished", dobro_ru_link_kind="shared")
        shift = f.make_shift(self.event, days_from_now=-2)
        self.with_id = f.make_user(dobro_ru_id="123456")
        self.empty = f.make_user()
        self.absent = f.make_user(dobro_ru_absent=True)
        self.no_show = f.make_user(dobro_ru_id="777")
        for u in (self.with_id, self.empty, self.absent):
            f.make_participation(u, shift)
        f.make_participation(self.no_show, shift, status="absent_unexcused", hours=0)

    def _texts(self, user):
        return list(BotOutbox.objects.filter(chat_id=user.telegram_id).values_list("text", flat=True))

    def test_messages_by_profile_state(self):
        set_hours_logged(self.event, self.manager, True)
        self.assertEqual(len(self._texts(self.with_id)), 1)
        self.assertIn("123456", self._texts(self.with_id)[0])
        self.assertEqual(len(self._texts(self.empty)), 1)
        self.assertIn("профил", self._texts(self.empty)[0].lower())
        self.assertEqual(self._texts(self.absent), [])
        self.assertEqual(self._texts(self.no_show), [])

    def test_toggle_back_and_forth_does_not_duplicate(self):
        set_hours_logged(self.event, self.manager, True)
        set_hours_logged(self.event, self.manager, False)
        set_hours_logged(self.event, self.manager, True)
        self.assertEqual(len(self._texts(self.with_id)), 1)

    def test_view_toggle_triggers_notice(self):
        from django.urls import reverse
        self.client.force_login(self.manager)
        self.client.post(reverse("event_dobro_toggle", args=[self.event.id]))
        self.assertEqual(len(self._texts(self.with_id)), 1)
