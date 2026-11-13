"""ФиП → функции (решение 2026-11-13).

Функция = блок колонки B ФиП (одна запись «функция» на мероприятие), а не каждая строка
«Позиция». Смена функции на день — от самого раннего check-in до самого позднего
check-out её строк (это время, к которому приходят волонтёры), «нужно людей» — сумма.
Позиции — только числом. Тим-лидеры — из колонки C: ячейка делится на людей
(«и», запятые, переносы), пометки «(суббота)/(воскресенье)» — день человека;
объединённая на несколько функций ячейка относится ко всем этим функциям.
Эталон — ручной внос «Студенческого кубка ноябрь 2026» на проде."""
from pathlib import Path

from django.test import SimpleTestCase

from blog.services.fap_functions import function_plan, split_leaders
from blog.services.fap_workbook import read_xlsx

CUP = Path(__file__).resolve().parents[1] / 'resources' / 'fap' / 'student-cup-2026.xlsx'
SAT, SUN = '2026-11-14', '2026-11-15'


class FunctionPlanTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.plan = function_plan(read_xlsx(CUP.read_bytes(), default_year=2026))
        cls.by_name = {fn['name']: fn for fn in cls.plan['functions']}

    def test_five_functions_not_seventeen_rows(self):
        self.assertEqual(len(self.plan['functions']), 5)
        self.assertIn('Организация выдачи пакетов участников', self.by_name)

    def test_shift_per_day_spans_checkin_checkout_and_sums_people(self):
        days = self.by_name['Организация выдачи пакетов участников']['days']
        self.assertEqual((days[SAT]['start'][11:16], days[SAT]['end'][11:16], days[SAT]['needed'], days[SAT]['positions']),
                         ('07:15', '17:00', 24, 3))
        self.assertEqual((days[SUN]['start'][11:16], days[SUN]['end'][11:16], days[SUN]['needed']), ('07:15', '17:45', 17))

    def test_zero_and_dash_rows_do_not_count(self):
        days = self.by_name['Реализация режиссерской программы']['days']
        self.assertEqual((days[SAT]['needed'], days[SAT]['positions']), (19, 6))   # без темпика (0)
        self.assertEqual((days[SUN]['end'][11:16], days[SUN]['needed'], days[SUN]['positions']), ('18:50', 10, 6))

    def test_leaders_split_with_days(self):
        start = {l['name']: l['days'] for l in self.by_name['Организация стартово-финишной зоны']['leaders']}
        self.assertEqual(start, {'Регина Авдонина': [SAT], 'Анастасия Михеева': [SUN]})
        pack = {l['name']: l['days'] for l in self.by_name['Организация выдачи пакетов участников']['leaders']}
        self.assertEqual(pack, {'Даниил Журавлев': None, 'Юрий Никитин': None})  # None — все дни

    def test_merged_leader_cell_applies_to_all_its_functions(self):
        for name in ('Организация системы хронометража', 'Реализация режиссерской программы'):
            leaders = {l['name']: l['days'] for l in self.by_name[name]['leaders']}
            self.assertEqual(leaders, {'Анастасия Арцова': [SAT], 'Анастасия Елкина': [SUN]}, name)


class SplitLeadersTests(SimpleTestCase):
    def test_variants(self):
        dates = [SAT, SUN]
        self.assertEqual(split_leaders(['Иван Петров и Олег Сидоров'], dates),
                         [{'name': 'Иван Петров', 'days': None}, {'name': 'Олег Сидоров', 'days': None}])
        self.assertEqual(split_leaders(['Анна Ли (сб), Вера Ким (вс)', 'Ольга Ро'], dates),
                         [{'name': 'Анна Ли', 'days': [SAT]}, {'name': 'Вера Ким', 'days': [SUN]}, {'name': 'Ольга Ро', 'days': None}])
        self.assertEqual(split_leaders(['Анна Ли (15.11)'], dates), [{'name': 'Анна Ли', 'days': [SUN]}])
