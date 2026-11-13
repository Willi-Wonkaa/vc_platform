"""/myapps: одно сообщение со всеми сменами (дата и время) и статусами
«на рассмотрении / принята / в резерве»; одна кнопка «Редактировать смены»."""
from datetime import datetime, timedelta

from django.test import TestCase, override_settings
from django.utils import timezone

from blog.models import ApplicationShiftDecision, EventGroup
from tg_bot import services, keyboards as kb
from tg_bot.handlers.volunteer import myapps_text
from . import factories as f


class BotMyAppsTests(TestCase):
    def setUp(self):
        self.user = f.make_user()
        group = EventGroup.objects.create(title='Кубок')
        event = f.make_event(title='Выдача пакетов', event_group=group)
        start = timezone.make_aware(datetime.combine(timezone.localdate() + timedelta(days=5), datetime.min.time())) + timedelta(hours=7, minutes=15)
        self.sat = f.make_shift(event, day=start.date(), start_time=start, end_time=start + timedelta(hours=9, minutes=45))
        self.sun = f.make_shift(event, day=start.date() + timedelta(days=1), start_time=start + timedelta(days=1), end_time=start + timedelta(days=1, hours=10))
        self.app = f.make_application(event, user=self.user, status='new', shifts=[self.sat, self.sun])
        ApplicationShiftDecision.objects.filter(application=self.app, shift=self.sat).update(status='approved')
        ApplicationShiftDecision.objects.filter(application=self.app, shift=self.sun).update(status='rejected')

    def test_text_lists_shifts_with_time_and_status(self):
        text = myapps_text(services.my_active_applications(self.user.id))
        self.assertIn('Кубок · Выдача пакетов', text)
        self.assertIn(f'{self.sat.day:%d.%m} 07:15–17:00 — принята', text)
        self.assertIn('— в резерве', text)

    @override_settings(TG_CUSTOM_EMOJI=False)
    def test_status_is_also_shown_by_marker_colour(self):
        """Статус смены виден с одного взгляда: принята — зелёный, резерв — синий."""
        text = myapps_text(services.my_active_applications(self.user.id))
        self.assertIn(f'🟢 {self.sat.day:%d.%m} 07:15–17:00 — принята', text)
        self.assertIn(f'🔵 {self.sun.day:%d.%m}', text)

    def test_single_edit_button_then_shift_choice(self):
        markup = kb.myapps_edit_button()
        self.assertEqual(len(markup.inline_keyboard), 1)
        shifts = services.my_shift_choices(self.user.id)
        self.assertEqual(len(shifts), 2)
        labels = [b.text for row in kb.my_shift_choice(shifts).inline_keyboard for b in row]
        self.assertTrue(any('07:15' in label for label in labels))
