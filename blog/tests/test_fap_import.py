"""Импорт ФиП в мероприятие по функциям (решение 2026-11-13) — и со страницы мероприятия,
и в миграции старой базы. Эталон — ручной внос «Студенческого кубка» на проде:
5 функций, по смене на день, план ролей пустой, тим-лидеры по людям и дням."""
from datetime import date
from pathlib import Path
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from blog.models import ApplicationShiftDecision, EventGroup, EventStaff
from blog.services.fap_functions import function_plan
from blog.services.fap_import import apply_functions
from blog.services.fap_workbook import read_xlsx
from blog.services.position_pool import position_function
from . import factories as f

CUP = Path(__file__).resolve().parents[1] / 'resources' / 'fap' / 'student-cup-2026.xlsx'
TODAY = date(2026, 11, 1)  # кубок 14–15.11 — «в будущем», как при реальной загрузке


@patch('blog.services.shift_roles.timezone.localdate', return_value=TODAY)
class FapImportByFunctionsTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Студенческий кубок ноябрь 2026')
        self.plan = function_plan(read_xlsx(CUP.read_bytes(), default_year=2026))
        names = ['Даниил Журавлев', 'Юрий Никитин', 'Регина Авдонина', 'Анастасия Михеева', 'Анастасия Елкина', 'Дарья Сазонова']
        self.people = {n: f.make_user(first_name=n.split()[0], last_name=n.split()[1]) for n in names}

    def functions(self):
        return {e.title: e for e in self.group.positions.all()}

    def test_five_functions_with_one_shift_per_day(self, _):
        apply_functions(self.manager, self.group, self.plan)
        events = self.functions()
        self.assertEqual(len(events), 5)
        pack = events['Организация выдачи пакетов участников']
        self.assertEqual(position_function(pack).name, 'Организация выдачи пакетов участников')
        shifts = list(pack.shifts.order_by('day'))
        self.assertEqual(len(shifts), 2)
        sat = shifts[0]
        self.assertEqual((timezone.localtime(sat.start_time).strftime('%H:%M'), timezone.localtime(sat.end_time).strftime('%H:%M'),
                          sat.volunteer_needed, sat.role_plan), ('07:15', '17:00', 24, []))

    def test_team_leads_by_person_and_day(self, _):
        report = apply_functions(self.manager, self.group, self.plan)
        start = self.functions()['Организация стартово-финишной зоны']
        self.assertTrue(EventStaff.objects.filter(event=start, user=self.people['Регина Авдонина'], staff_role='team_lead').exists())
        sat, sun = start.shifts.order_by('day')
        regina = ApplicationShiftDecision.objects.filter(application__user=self.people['Регина Авдонина'], shift__event=start)
        self.assertEqual(regina.get(shift=sat).status, 'approved')
        self.assertEqual(regina.get(shift=sun).status, 'rejected')  # чужой день — резерв
        timing = self.functions()['Организация системы хронометража']
        self.assertTrue(EventStaff.objects.filter(event=timing, user=self.people['Анастасия Елкина']).exists())
        self.assertIn('Анастасия Арцова', report['leaders_missing'])

    def test_reapply_does_not_duplicate(self, _):
        apply_functions(self.manager, self.group, self.plan)
        apply_functions(self.manager, self.group, self.plan)
        self.assertEqual(self.group.positions.count(), 5)
        self.assertEqual(sum(e.shifts.count() for e in self.group.positions.all()), 10)


class FindLeaderTests(TestCase):
    """Имена тим-лидеров в ФиП пишут по-разному: «Даша», «Вова», «Наталия», «@ник»."""

    def test_variants(self):
        from blog.services.fap_import import _find_leader
        dasha = f.make_user(first_name='Дарья', last_name='Сазонова')
        vova = f.make_user(first_name='Владимир', last_name='Голубинский')
        natalia = f.make_user(first_name='Наталья', last_name='Кулешова')
        andrey = f.make_user(first_name='Андрей', last_name='Иванов', telegram_username='Crayz9')
        self.assertEqual(_find_leader('Даша Сазонова'), dasha)
        self.assertEqual(_find_leader('Голубинский Вова'), vova)
        self.assertEqual(_find_leader('Наталия Кулешова'), natalia)
        self.assertEqual(_find_leader('Андрей @Crayz9'), andrey)

    def test_ambiguous_diminutive_is_not_guessed(self):
        from blog.services.fap_import import _find_leader
        f.make_user(first_name='Александр', last_name='Байрак')
        f.make_user(first_name='Александра', last_name='Байрак')
        self.assertIsNone(_find_leader('Саша Байрак'))
