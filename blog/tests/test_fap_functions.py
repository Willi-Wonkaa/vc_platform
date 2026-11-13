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


class RealFapLeaderCellsTests(SimpleTestCase):
    """Ячейки тим-лидеров из ФиП 2026 (БФБ, Ночной, Белые ночи, МПМ, Эстафета)."""
    AUG = ['2026-08-20', '2026-08-21', '2026-08-22', '2026-08-23']
    JUNE = ['2026-06-18', '2026-06-19', '2026-06-20']  # чт, пт, сб

    def leaders(self, raw, dates):
        return {l['name']: l['days'] for l in split_leaders(raw, dates)}

    def test_comma_inside_parentheses_does_not_split_a_person(self):
        self.assertEqual(self.leaders(['Ксения Звягина (20, 21), Андрей Финодин (20)'], self.AUG),
                         {'Ксения Звягина': ['2026-08-20', '2026-08-21'], 'Андрей Финодин': ['2026-08-20']})

    def test_weekdays_with_extra_text(self):
        self.assertEqual(self.leaders(['Анастасия Ёлкина (пт, сб)', 'Савелий Чупин (чт, пт с 15:00, сб)'], self.JUNE),
                         {'Анастасия Ёлкина': self.JUNE[1:], 'Савелий Чупин': self.JUNE})

    def test_day_of_month_and_dates(self):
        may = ['2026-05-14', '2026-05-15', '2026-05-16']
        self.assertEqual(self.leaders(['Григорий Дятчин (14.05)\nСофья Позднякова (15, 16)'], may),
                         {'Григорий Дятчин': may[:1], 'Софья Позднякова': may[1:]})

    def test_person_in_parentheses_and_notes(self):
        self.assertEqual(self.leaders(['ИТМО (Артем Бердичевский)', 'Марина Красникова (медали)', 'Дарья Сазонова и'], self.AUG),
                         {'Артем Бердичевский': None, 'Марина Красникова': None, 'Дарья Сазонова': None})


class RealFapTimesTests(SimpleTestCase):
    """«Эстафета по Садовому 2026»: вкладка «Лист1», check-in «10:10/20:30», «7:15 / 11:15»,
    «06:45:00» (только приход), а в день забега у большинства строк — только «время работы
    зоны». Смена строится по check-in/out, иначе — по работе зоны (с предупреждением)."""
    RELAY = Path(__file__).resolve().parents[1] / 'resources' / 'fap' / 'relay-2026.xlsx'

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.plan = function_plan(read_xlsx(cls.RELAY.read_bytes(), default_year=2026))
        cls.by_name = {fn['name']: fn for fn in cls.plan['functions']}

    def span(self, name, day):
        item = self.by_name[name]['days'][day]
        return item['start'][11:16], item['end'][11:16], item['needed']

    def test_slash_interval(self):
        self.assertEqual(self.span('Организация выдачи пакетов участников', '2026-05-15'), ('10:10', '20:30', 62))

    def test_checkin_only_start_uses_zone_end(self):
        self.assertEqual(self.span('Волонтёры старта', '2026-05-16'), ('06:45', '08:30', 25))

    def test_zone_time_when_no_checkin(self):
        self.assertEqual(self.span('Волонтёры дистанции', '2026-05-16')[:2], ('07:15', '10:15'))
        self.assertEqual(self.span('Волонтёры финиша', '2026-05-16')[:2], ('07:00', '11:30'))
        self.assertTrue(any('по времени работы зоны' in w for w in self.plan['warnings']))

    def test_race_day_functions_have_shifts(self):
        race = {fn['name'] for fn in self.plan['functions'] if '2026-05-16' in fn['days']}
        self.assertEqual(len(race), len(self.plan['functions']) - 1)  # кроме выдачи пакетов
        self.assertNotIn('Организация выдачи пакетов участников', race)
