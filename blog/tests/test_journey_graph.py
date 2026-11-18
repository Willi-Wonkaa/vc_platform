"""REQ-STAT-002: граф пользовательских путей."""
import datetime
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import InteractionLog, JourneyEdgeDay
from blog.services import journey_graph as jg
from . import factories as f

T0 = timezone.now().replace(hour=12, minute=0, second=0, microsecond=0)


def web(user, view, minutes, **kw):
    log = InteractionLog.objects.create(
        source='web', user=user, action='x',
        detail={'method': 'GET', 'view': view, 'status': 200, 'ajax': False, **kw})
    InteractionLog.objects.filter(pk=log.pk).update(created_at=T0 + datetime.timedelta(minutes=minutes))
    return log


def bot(user, text, minutes, kind='message', button=''):
    log = InteractionLog.objects.create(
        source='bot', user=user, telegram_id=getattr(user, 'telegram_id', '') or '77', action='y',
        detail={'kind': kind, 'data': text, 'button': button})
    InteractionLog.objects.filter(pk=log.pk).update(created_at=T0 + datetime.timedelta(minutes=minutes))
    return log


def edges():
    return {(e.role, e.from_source, e.from_step, e.to_source, e.to_step): e.count for e in JourneyEdgeDay.objects.all()}


class JourneyBuildTests(TestCase):
    def setUp(self):
        self.u = f.make_user()

    def test_edges_and_counts(self):
        web(self.u, 'event_list', 0); web(self.u, 'event_detail', 1); web(self.u, 'event_list', 2)
        web(self.u, 'event_detail', 3)
        jg.update_new_logs()
        e = edges()
        self.assertEqual(e[('volunteer', 'web', 'event_list', 'web', 'event_detail')], 2)
        self.assertEqual(e[('volunteer', 'web', 'event_detail', 'web', 'event_list')], 1)

    def test_reload_not_a_transition_and_post_ignored(self):
        web(self.u, 'event_list', 0); web(self.u, 'event_list', 1)
        InteractionLog.objects.create(source='web', user=self.u, action='p', detail={'method': 'POST', 'view': 'x', 'status': 200})
        jg.update_new_logs()
        self.assertEqual(edges(), {})

    def test_bot_to_web_edge_and_normalization(self):
        bot(self.u, '/start', 0); bot(self.u, 'привет', 1)
        bot(self.u, 'apply:5', 2, kind='callback', button='Подать заявку')
        web(self.u, 'event_detail', 3)
        jg.update_new_logs()
        e = edges()
        self.assertEqual(e[('volunteer', 'bot', '/start', 'bot', 'текст')], 1)
        self.assertEqual(e[('volunteer', 'bot', 'текст', 'bot', 'кнопка: Подать заявку')], 1)
        self.assertEqual(e[('volunteer', 'bot', 'кнопка: Подать заявку', 'web', 'event_detail')], 1)

    def test_session_split_by_pause(self):
        web(self.u, 'event_list', 0); web(self.u, 'event_detail', 31)
        jg.update_new_logs()
        self.assertEqual(edges(), {})

    def test_incremental_and_idempotent(self):
        web(self.u, 'event_list', 0); web(self.u, 'event_detail', 1)
        jg.update_new_logs(); jg.update_new_logs()
        self.assertEqual(sum(edges().values()), 1)
        web(self.u, 'dashboard', 2)  # продолжение сессии между запусками
        jg.update_new_logs()
        self.assertEqual(edges()[('volunteer', 'web', 'event_detail', 'web', 'dashboard')], 1)
        self.assertEqual(sum(edges().values()), 2)

    def test_identity_by_telegram_when_no_profile(self):
        for m, t in ((0, '/start'), (1, '/help')):
            log = InteractionLog.objects.create(source='bot', telegram_id='9', action='z', detail={'kind': 'message', 'data': t})
            InteractionLog.objects.filter(pk=log.pk).update(created_at=T0 + datetime.timedelta(minutes=m))
        jg.update_new_logs()
        self.assertEqual(edges()[('guest', 'bot', '/start', 'bot', '/help')], 1)

    def test_manager_role(self):
        m = f.make_manager()
        web(m, 'a', 0); web(m, 'b', 1)
        jg.update_new_logs()
        self.assertIn(('manager', 'web', 'a', 'web', 'b'), edges())


class JourneyFilterTests(TestCase):
    def setUp(self):
        self.u = f.make_user(); self.m = f.make_manager()
        web(self.u, 'a', 0); web(self.u, 'b', 1); bot(self.u, '/start', 2); web(self.u, 'c', 3)
        web(self.m, 'x', 0); web(self.m, 'y', 1)
        jg.update_new_logs()
        self.d = (T0.date() - datetime.timedelta(days=1), T0.date() + datetime.timedelta(days=1))

    def test_role_and_source_filters(self):
        g = jg.graph_data(['volunteer'], ['web'], *self.d)
        self.assertEqual({(e['from'], e['to']) for e in g['edges']}, {('web:a', 'web:b')})
        g = jg.graph_data(['volunteer'], ['web', 'bot'], *self.d)
        self.assertEqual(len(g['edges']), 3)
        g = jg.graph_data([], [], *self.d)  # никого = все
        self.assertEqual(len(g['edges']), 4)
        self.assertEqual(len(jg.graph_data(['manager'], [], *self.d)['edges']), 1)

    def test_bot_to_web_marked(self):
        bot(self.u, 'ещё', 10); web(self.u, 'c2', 11)
        jg.update_new_logs()
        g = jg.graph_data(['volunteer'], ['web', 'bot'], *self.d)
        self.assertTrue(any(e['cross'] for e in g['edges']))

    def test_person_path(self):
        steps = jg.person_path(self.u.pk, *self.d)
        self.assertEqual([s['step'] for s in steps], ['a', 'b', '/start', 'c'])


@override_settings(ANALYTICS_ADMIN_TG_IDS=['777'])
class JourneyViewTests(TestCase):
    def setUp(self):
        self.admin = f.make_manager(telegram_id='777')
        self.u = f.make_user()
        web(self.u, 'a', 0); web(self.u, 'b', 1)

    def test_access(self):
        mgr = f.make_manager()
        self.client.force_login(mgr)
        for name in ('analytics_journey_data', 'analytics_journey_person'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403)
        self.assertEqual(self.client.post(reverse('analytics_journey_refresh')).status_code, 403)

    def test_dashboard_section_and_data(self):
        self.client.force_login(self.admin)
        r = self.client.get(reverse('analytics_dashboard'))
        self.assertContains(r, 'Граф путей'); self.assertContains(r, 'data-chip-select')
        self.assertEqual(self.client.get(reverse('analytics_journey_data')).status_code, 200)

    def test_refresh_button(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('analytics_journey_refresh')).status_code, 405)
        r = self.client.post(reverse('analytics_journey_refresh'))
        self.assertTrue(r.json()['ok'])
        r = self.client.get(reverse('analytics_journey_data'), {'role': 'volunteer', 'source': 'web'})
        self.assertEqual(len(r.json()['edges']), 1)
        r = self.client.get(reverse('analytics_journey_person'), {'user': self.u.pk})
        self.assertEqual(len(r.json()['steps']), 2)

    def test_management_command(self):
        out = StringIO()
        call_command('journey_graph_update', stdout=out)
        self.assertIn('Обработано событий', out.getvalue())
        self.assertEqual(sum(edges().values()), 1)
