"""REQ-BOT-007: /myapps — у принятой заявки ниже цитатой основная информация: чат, Добро.ру,
время, место; чего нет — «Будет позже»."""
from django.test import TestCase

from blog.models import ApplicationShiftDecision, EventGroup
from tg_bot import services
from tg_bot.handlers.volunteer import myapps_text
from . import factories as f


class MyAppsInfoTests(TestCase):
    def setUp(self):
        self.user = f.make_user()
        self.group = EventGroup.objects.create(title='Скорость')
        self.event = f.make_event(title='Старт', event_group=self.group)
        self.shift = f.make_shift(self.event, days_from_now=4)

    def text(self):
        return myapps_text(services.my_active_applications(self.user.id))

    def approve(self):
        app = f.make_application(self.event, user=self.user, status='new', shifts=[self.shift])
        ApplicationShiftDecision.objects.filter(application=app).update(status='approved')
        app.status = 'approved'
        app.save(update_fields=['status'])
        return app

    def test_approved_application_shows_info_quote_with_links(self):
        """REQ-BOT-007: чат, Добро.ру, время и место — в цитате под принятой заявкой."""
        location = f.make_location('Лужники')
        location.map_link = 'https://maps.example/luzh'
        location.save()
        self.event.location = location
        self.event.chat_link = 'https://t.me/+chat'
        self.event.dobro_ru_link_kind = 'unique'
        self.event.dobro_ru_link = 'https://dobro.ru/event/1'
        self.event.save()
        self.approve()
        text = self.text()
        self.assertIn('<blockquote>', text)
        quote = text[text.index('<blockquote>'):text.index('</blockquote>')]
        self.assertIn('https://t.me/+chat', quote)
        self.assertIn('https://dobro.ru/event/1', quote)
        self.assertIn(f'{self.shift.day:%d.%m}', quote)
        self.assertIn('Лужники', quote)
        self.assertNotIn('Будет позже', quote)

    def test_missing_info_is_will_be_later(self):
        """REQ-BOT-007: нет чата, Добро.ру и места — «Будет позже» на их месте; время есть всегда."""
        self.approve()
        quote = self.text().split('<blockquote>', 1)[1]
        self.assertEqual(quote.count('Будет позже'), 3)

    def test_group_dobro_link_is_used_when_position_has_none(self):
        """REQ-BOT-007: ссылка Добро.ру мероприятия подходит и для его позиции."""
        self.group.dobro_ru_link = 'https://dobro.ru/event/77'
        self.group.save()
        self.approve()
        self.assertIn('https://dobro.ru/event/77', self.text())

    def test_pending_application_has_no_info_quote(self):
        """REQ-BOT-007: пока заявка на рассмотрении — цитаты нет."""
        f.make_application(self.event, user=self.user, status='new', shifts=[self.shift])
        self.assertNotIn('<blockquote>', self.text())
