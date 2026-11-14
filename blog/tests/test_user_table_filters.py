"""Таблица «Пользователи»: ФИО в трёх колонках, способ связи строкой, фильтры как в Excel.

Фильтры работают в браузере (tables.js::initReportTableTools) по типу колонки из
`data-filterable` — сервер обязан отдать правильную разметку и значения для фильтров.
"""
import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from . import factories as f


class UserTableFilterMarkupTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.manager = f.make_manager()
        today = timezone.localdate()
        cls.person = f.make_user(
            last_name='Иванова', first_name='Мария', middle_name='Петровна',
            birthday=today.replace(year=today.year - 25) - datetime.timedelta(days=1),
            preferred_contact_methods=['telegram', 'phone'],
        )
        cls.person.total_event_count = 7
        cls.person.save(update_fields=['total_event_count'])

    def setUp(self):
        self.client.force_login(self.manager)

    def _row(self):
        html = self.client.get(reverse('user_list')).content.decode()
        start = html.index(f'/profile/{self.person.pk}/') if f'/profile/{self.person.pk}/' in html else html.index('Иванова')
        return html, html[html.rfind('<tr', 0, start):html.index('</tr>', start)]

    def test_full_name_split_into_three_columns(self):
        html, row = self._row()
        for header in ('>Фамилия<', '>Имя<', '>Отчество<'):
            self.assertIn(header, html)
        self.assertIn('data-label="Отчество"', row)
        self.assertIn('Петровна', row)

    def test_contact_methods_rendered_as_comma_string(self):
        _, row = self._row()
        self.assertIn('Телеграм, Звонок', row)

    def test_typed_filters_declared_on_headers(self):
        html, row = self._row()
        self.assertIn('data-report-tools', html)
        self.assertRegex(html, r'<th[^>]*data-filterable="number"[^>]*>Возраст')
        self.assertRegex(html, r'<th[^>]*data-filterable="set"[^>]*>Способ связи')
        self.assertRegex(html, r'<th[^>]*data-filterable="number"[^>]*>Мероприятия')
        # Число для фильтра — «всё время», отдельно от подписи «сезон / всё время».
        self.assertIn('data-filter-value="7"', row)
        self.assertIn('data-filter-value="25"', row)
