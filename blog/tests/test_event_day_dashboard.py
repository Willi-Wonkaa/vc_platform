"""REQ-EVT-006 (дашборд дня мероприятия) и REQ-EVT-007 (общий список волонтёров мероприятия)."""
import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from blog.models import (EventCategory, EventCategoryMap, EventGroup, ShiftAttendance, ShiftMeal,
                         ShiftMealSlot)
from blog.services import event_day_dashboard as edd
from data_base import data_controller as dc
from . import factories as f


def _function(event, name):
    category, _ = EventCategory.objects.get_or_create(name=name, defaults={'kind': 'function'})
    EventCategoryMap.objects.create(event=event, category=category)


class DayDashboardBase(TestCase):
    """Две функции: «Регистрация» (смены сегодня и вчера) и «Навигация» (смена сегодня);
    «Финиш» — только завтра. Сегодня в «Регистрации» одобрены u1, u2, u3 (u5 — новая заявка),
    в «Навигации» — u4. Пришли u1 (QR), u2 (участие attended), u4; u1 получил «Обед» и «Ужин»."""

    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Марафон')
        self.today = timezone.localdate()
        self.reg = f.make_event(event_group=self.group, title='Регистрация')
        self.nav = f.make_event(event_group=self.group, title='Навигация')
        self.fin = f.make_event(event_group=self.group, title='Финиш')
        _function(self.reg, 'Регистрация участников')
        _function(self.nav, 'Навигация')
        _function(self.fin, 'Финиш')
        self.reg_today = self._shift(self.reg, 0)
        self.reg_yday = self._shift(self.reg, -1)
        self.nav_today = self._shift(self.nav, 0)
        self.fin_tomorrow = self._shift(self.fin, 1)
        self.u1, self.u2, self.u3, self.u4, self.u5 = (
            f.make_user(last_name=n, first_name='Имя' + n, telegram_username='nick' + n, phone='+7911111111' + str(i),
                        birthday=datetime.date(2000, 1, 1))
            for i, n in enumerate(['Антонов', 'Борисов', 'Васильев', 'Григорьев', 'Дмитриев']))
        for user in (self.u2, self.u3):
            f.make_application(self.reg, user, status='approved', shifts=[self.reg_today])
        f.make_application(self.reg, self.u1, status='approved', shifts=[self.reg_today, self.reg_yday])
        f.make_application(self.nav, self.u4, status='approved', shifts=[self.nav_today])
        f.make_application(self.reg, self.u5, status='new', shifts=[self.reg_today])
        now = timezone.now()
        ShiftAttendance.objects.create(shift=self.reg_today, user=self.u1, entered_at=now)
        f.make_participation(self.u2, self.reg_today, status='attended')
        ShiftAttendance.objects.create(shift=self.nav_today, user=self.u4, entered_at=now)
        ShiftAttendance.objects.create(shift=self.reg_yday, user=self.u1, entered_at=now)
        self.lunch = ShiftMealSlot.objects.create(shift=self.reg_today, title='Обед', position=0)
        self.dinner = ShiftMealSlot.objects.create(shift=self.reg_today, title='Ужин', position=1)
        ShiftMeal.objects.create(shift=self.reg_today, slot=self.lunch, user=self.u1)
        ShiftMeal.objects.create(shift=self.reg_today, slot=self.dinner, user=self.u1)
        yday_lunch = ShiftMealSlot.objects.create(shift=self.reg_yday, title='Обед', position=0)
        ShiftMeal.objects.create(shift=self.reg_yday, slot=yday_lunch, user=self.u1)
        self.dashboard_url = reverse('event_group_dashboard', args=[self.group.pk])
        self.roster_url = reverse('event_group_roster', args=[self.group.pk])

    def _shift(self, event, offset):
        day = self.today + datetime.timedelta(days=offset)
        tz = timezone.get_current_timezone()
        start = timezone.make_aware(datetime.datetime.combine(day, datetime.time(9, 0)), tz)
        return f.make_shift(event, day=day, start_time=start, end_time=start + datetime.timedelta(hours=4), volunteer_needed=5)


class DayDashboardServiceTests(DayDashboardBase):
    def nums(self, row):
        return row['expected'], row['arrived'], row['ate'], row['to_feed']

    def test_REQ_EVT_006_numbers_for_today(self):
        data = edd.day_dashboard(self.group, self.today)
        by_label = {r['label']: r for r in data['functions']}
        self.assertEqual(set(by_label), {'Регистрация участников', 'Навигация'})
        self.assertEqual(self.nums(by_label['Регистрация участников']), (3, 2, 1, 1))
        self.assertEqual(self.nums(by_label['Навигация']), (1, 1, 0, 1))
        self.assertEqual([(m['title'], m['ate']) for m in by_label['Регистрация участников']['meals']], [('Обед', 1), ('Ужин', 1)])
        self.assertEqual(self.nums(data['total']), (4, 3, 1, 2))
        self.assertEqual((data['total']['arrived_pct'], data['total']['ate_pct']), (75, 33))

    def test_REQ_EVT_006_other_day_and_function_without_shift_is_absent(self):
        yesterday = edd.day_dashboard(self.group, self.today - datetime.timedelta(days=1))
        self.assertEqual([(r['label'], self.nums(r)) for r in yesterday['functions']], [('Регистрация участников', (1, 1, 1, 0))])
        tomorrow = edd.day_dashboard(self.group, self.today + datetime.timedelta(days=1))
        self.assertEqual([(r['label'], self.nums(r)) for r in tomorrow['functions']], [('Финиш', (0, 0, 0, 0))])

    def test_REQ_EVT_006_person_in_two_functions_counted_once_in_total(self):
        f.make_application(self.nav, self.u1, status='approved', shifts=[self.nav_today])
        ShiftAttendance.objects.create(shift=self.nav_today, user=self.u1, entered_at=timezone.now())
        data = edd.day_dashboard(self.group, self.today)
        self.assertEqual(self.nums({r['label']: r for r in data['functions']}['Навигация']), (2, 2, 0, 2))
        self.assertEqual(data['total']['expected'], 4)

    def test_REQ_EVT_006_query_count_does_not_grow_with_people(self):
        edd.day_dashboard(self.group, self.today)
        with self.assertNumQueries(7):
            edd.day_dashboard(self.group, self.today)
        for _i in range(5):
            user = f.make_user()
            f.make_application(self.nav, user, status='approved', shifts=[self.nav_today])
            ShiftAttendance.objects.create(shift=self.nav_today, user=user, entered_at=timezone.now())
        with self.assertNumQueries(7):
            edd.day_dashboard(self.group, self.today)


class DayDashboardViewTests(DayDashboardBase):
    def test_REQ_EVT_006_default_day_is_today_and_day_param(self):
        self.client.force_login(self.manager)
        resp = self.client.get(self.dashboard_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['day'], self.today)
        self.assertEqual(len(resp.context['dashboard']['functions']), 2)
        self.assertContains(resp, 'data-day-bars')
        self.assertContains(resp, 'id="day-dashboard-data"')
        resp = self.client.get(self.dashboard_url, {'day': (self.today - datetime.timedelta(days=1)).isoformat()})
        self.assertEqual(len(resp.context['dashboard']['functions']), 1)
        self.assertEqual(self.client.get(self.dashboard_url, {'day': 'мусор'}).context['day'], self.today)

    def test_REQ_EVT_006_access_by_role(self):
        volunteer = self.u3
        self.client.force_login(volunteer)
        self.assertEqual(self.client.get(self.dashboard_url).status_code, 403)
        self.assertNotContains(self.client.get(reverse('event_group_detail', args=[self.group.pk])), self.dashboard_url)
        foreign_leader = f.make_team_leader()
        f.assign_team_leader(f.make_event(event_group=EventGroup.objects.create(title='Другое')), foreign_leader)
        self.client.force_login(foreign_leader)
        self.assertEqual(self.client.get(self.dashboard_url).status_code, 403)
        leader = f.make_team_leader()
        f.assign_team_leader(self.nav, leader)
        temp_leader = f.make_user()
        f.assign_team_leader(self.reg, temp_leader)
        hq_user = f.make_user()
        dc.create_hq(self.group, self.today, hq_user, self.manager)
        for user in (self.manager, leader, temp_leader, hq_user):
            self.client.force_login(user)
            self.assertEqual(self.client.get(self.dashboard_url).status_code, 200, user)
            self.assertContains(self.client.get(reverse('event_group_detail', args=[self.group.pk])), self.dashboard_url)
        yesterday_hq = f.make_user()
        dc.create_hq(self.group, self.today - datetime.timedelta(days=2), yesterday_hq, self.manager)
        self.client.force_login(yesterday_hq)
        self.assertEqual(self.client.get(self.dashboard_url).status_code, 403)
        self.assertEqual(self.client.get(self.dashboard_url, {'day': (self.today - datetime.timedelta(days=2)).isoformat()}).status_code, 200)


class RosterTests(DayDashboardBase):
    def test_REQ_EVT_007_row_per_person_and_day_cells(self):
        data = edd.group_roster(self.group)
        self.assertEqual([d for d in data['days']], [self.today - datetime.timedelta(days=1), self.today, self.today + datetime.timedelta(days=1)])
        rows = {r['user'].pk: r for r in data['rows']}
        self.assertEqual(set(rows), {self.u1.pk, self.u2.pk, self.u3.pk, self.u4.pk})
        u1 = rows[self.u1.pk]
        self.assertEqual([len(c['entries']) for c in u1['cells']], [1, 1, 0])
        today_cell = u1['cells'][1]['entries'][0]
        self.assertEqual(today_cell['label'], 'Регистрация участников')
        self.assertTrue(today_cell['arrived'])
        self.assertEqual((today_cell['ate'], today_cell['meals_total']), (2, 2))
        u3 = rows[self.u3.pk]['cells'][1]['entries'][0]
        self.assertEqual((u3['arrived'], u3['ate'], u3['meals_total']), (False, 0, 2))
        u4 = rows[self.u4.pk]['cells'][1]['entries'][0]
        self.assertEqual((u4['label'], u4['arrived'], u4['ate'], u4['meals_total']), ('Навигация', True, 0, 1))
        self.assertTrue(rows[self.u2.pk]['cells'][1]['entries'][0]['arrived'])
        self.assertEqual(rows[self.u1.pk]['age'], edd.age_of(datetime.date(2000, 1, 1)))
        self.assertTrue(edd.can_see_roster_phones(self.manager, self.group))
        self.assertFalse(edd.can_see_roster_phones(self.u3, self.group))

    def test_REQ_EVT_007_page_renders_table_with_dash_and_marks(self):
        self.client.force_login(self.manager)
        resp = self.client.get(self.roster_url)
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        for marker in ('data-sortable', 'data-hideable-columns', 'data-table-filter="#roster-table"', 'table-scroll',
                       'Антонов', 'https://t.me/nickАнтонов', '+79111111110', 'Регистрация участников', '🍽 2/2', '—'):
            self.assertIn(marker, html)

    def test_REQ_EVT_007_access_and_phone_visibility(self):
        self.client.force_login(self.u3)
        self.assertEqual(self.client.get(self.roster_url).status_code, 403)
        leader = f.make_team_leader()
        f.assign_team_leader(self.nav, leader)
        self.client.force_login(leader)
        self.assertContains(self.client.get(self.roster_url), '+79111111110')
        hq_user = f.make_user()
        dc.create_hq(self.group, self.today, hq_user, self.manager)
        self.client.force_login(hq_user)
        self.assertContains(self.client.get(self.roster_url), '+79111111110')
        temp_leader = f.make_user()
        f.assign_team_leader(self.reg, temp_leader)
        self.client.force_login(temp_leader)
        resp = self.client.get(self.roster_url)
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, '+79111111110')
        self.assertNotContains(resp, 'Телефон')

    def test_REQ_EVT_007_query_count_does_not_grow_with_people(self):
        edd.group_roster(self.group)
        with self.assertNumQueries(8):
            edd.group_roster(self.group)
        for _i in range(5):
            user = f.make_user()
            f.make_application(self.nav, user, status='approved', shifts=[self.nav_today])
            ShiftAttendance.objects.create(shift=self.nav_today, user=user, entered_at=timezone.now())
        with self.assertNumQueries(8):
            edd.group_roster(self.group)


    def test_REQ_EVT_007_react_payload_does_not_expose_phone_to_temporary_leader(self):
        import json
        import re
        def payload(response):
            raw = re.search(r'<script id="runc-react-data" type="application/json">(.*?)</script>',
                            response.content.decode(), re.S)
            self.assertIsNotNone(raw)
            return json.loads(raw.group(1))
        leader = f.make_user()
        f.assign_team_leader(self.reg, leader)
        self.client.force_login(leader)
        restricted = payload(self.client.get(self.roster_url))
        self.assertFalse(restricted['showPhone'])
        self.assertTrue(restricted['rows'])
        for row in restricted['rows']:
            self.assertNotIn('phone', row)
            self.assertNotIn('+79111111110', row['searchText'])
        self.client.force_login(self.manager)
        allowed = payload(self.client.get(self.roster_url))
        self.assertTrue(allowed['showPhone'])
        self.assertIn('+79111111110', [row['phone'] for row in allowed['rows']])

    def test_REQ_EVT_006_react_payload_keeps_server_totals(self):
        import json
        import re
        self.client.force_login(self.manager)
        response = self.client.get(self.dashboard_url)
        raw = re.search(r'<script id="runc-react-data" type="application/json">(.*?)</script>',
                        response.content.decode(), re.S)
        self.assertIsNotNone(raw)
        data = json.loads(raw.group(1))
        self.assertEqual([metric['value'] for metric in data['metrics']], [4, 3, 1, 2])
        self.assertEqual(len(data['rows']), 2)
