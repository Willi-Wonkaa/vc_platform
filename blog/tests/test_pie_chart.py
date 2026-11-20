"""REQ-EVT-006 (2026-11-20): итоги дня — классические круговые диаграммы (сектора с подписями
и процентами, явные цвета — оформление темы их не перекрашивает)."""
from django.template import Context, Template
from django.test import SimpleTestCase


def render(part, whole):
    return Template("{% load custom_tags %}{% pie_chart 'Явка' 'Пришли' part 'Не пришли' whole 'arrived' %}").render(
        Context({'part': part, 'whole': whole}))


class PieChartTests(SimpleTestCase):
    def test_two_slices_with_labels_and_percents(self):
        html = render(5, 19)
        self.assertIn('<svg', html)
        self.assertEqual(html.count('<path'), 2)
        self.assertIn('Пришли', html)
        self.assertIn('26%', html)       # 5 из 19
        self.assertIn('74%', html)
        self.assertIn('style="fill:', html)  # цвет явно, а не от темы

    def test_full_and_empty(self):
        self.assertIn('100%', render(4, 4))
        self.assertIn('<circle', render(4, 4))
        self.assertIn('нет данных', render(0, 0))
