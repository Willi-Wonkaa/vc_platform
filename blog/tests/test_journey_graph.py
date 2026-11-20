"""REQ-STAT-002 / REQ-STAT-003: граф пользовательских путей (версия 2)."""
import datetime
from io import StringIO
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import InteractionLog, JourneyStep
from blog.services import journey_graph as jg
from . import factories as f

T0 = timezone.now().replace(hour=12, minute=0, second=0, microsecond=0)
DAY = (T0.date() - datetime.timedelta(days=1), T0.date() + datetime.timedelta(days=1))
ENTRY, EXIT = jg.ENTRY_ID, jg.EXIT_ID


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


def edges(g):
    return {(e['from'], e['to']): e['count'] for e in g['edges']}


class GraphTestCase(TestCase):
    def setUp(self):
        cache.clear()


class JourneyStepsTests(GraphTestCase):
    """REQ-STAT-002: логи → шаги человека (с ролью на момент обработки)."""

    def setUp(self):
        super().setUp()
        self.u = f.make_user()

    def test_steps_saved_with_role_reload_and_post_ignored(self):
        web(self.u, 'event_list', 0); web(self.u, 'event_list', 1)
        InteractionLog.objects.create(source='web', user=self.u, action='p', detail={'method': 'POST', 'view': 'x', 'status': 200})
        web(self.u, 'event_detail', 2)
        jg.update_new_logs()
        self.assertEqual(list(JourneyStep.objects.order_by('at').values_list('step', 'role')),
                         [('event_list', 'volunteer'), ('event_detail', 'volunteer')])

    def test_bot_normalization(self):
        bot(self.u, '/start', 0); bot(self.u, 'привет', 1)
        bot(self.u, 'apply:5', 2, kind='callback', button='Подать заявку')
        jg.update_new_logs()
        self.assertEqual(list(JourneyStep.objects.order_by('at').values_list('source', 'step')),
                         [('bot', '/start'), ('bot', 'текст'), ('bot', 'кнопка: Подать заявку')])

    def test_incremental_and_idempotent(self):
        web(self.u, 'a', 0); web(self.u, 'b', 1)
        jg.update_new_logs(); jg.update_new_logs()
        self.assertEqual(JourneyStep.objects.count(), 2)
        web(self.u, 'c', 2)
        self.assertEqual(jg.update_new_logs(), 1)
        self.assertEqual(JourneyStep.objects.count(), 3)

    def test_identity_by_telegram_when_no_profile_is_guest(self):
        for m, t in ((0, '/start'), (1, '/help')):
            log = InteractionLog.objects.create(source='bot', telegram_id='9', action='z', detail={'kind': 'message', 'data': t})
            InteractionLog.objects.filter(pk=log.pk).update(created_at=T0 + datetime.timedelta(minutes=m))
        jg.update_new_logs()
        self.assertEqual(set(JourneyStep.objects.values_list('ident', 'role')), {('t9', 'guest')})

    def test_legacy_steps_without_role_get_current_role(self):
        m = f.make_manager()
        JourneyStep.objects.create(ident=f'u{m.pk}', user=m, source='web', step='a', at=T0, role='')
        jg.update_new_logs()
        self.assertEqual(JourneyStep.objects.get().role, 'manager')


class JourneyGraphTests(GraphTestCase):
    """REQ-STAT-002: узлы/рёбра с числами, «Вход»/«Выход», полосы бот/сайт."""

    def setUp(self):
        super().setUp()
        self.u = f.make_user()

    def test_edges_with_counts_and_entry_exit(self):
        web(self.u, 'event_list', 0); web(self.u, 'event_detail', 1); web(self.u, 'event_list', 2)
        web(self.u, 'event_detail', 3)
        jg.update_new_logs()
        g = jg.graph_data(['volunteer'], ['web'], *DAY)
        e = edges(g)
        self.assertEqual(e[('web:event_list', 'web:event_detail')], 2)
        self.assertEqual(e[('web:event_detail', 'web:event_list')], 1)
        self.assertEqual(e[(ENTRY, 'web:event_list')], 1)
        self.assertEqual(e[('web:event_detail', EXIT)], 1)
        self.assertEqual(g['sessions'], 1)
        kinds = {n['id']: n['kind'] for n in g['nodes']}
        self.assertEqual((kinds[ENTRY], kinds[EXIT]), ('entry', 'exit'))
        self.assertTrue(all('count' in x for x in g['edges']))

    def test_node_lanes_and_cross_edge(self):
        bot(self.u, '/start', 0); bot(self.u, 'apply:5', 1, kind='callback', button='Подать заявку')
        web(self.u, 'event_detail', 2)
        jg.update_new_logs()
        g = jg.graph_data([], [], *DAY)
        src = {n['id']: n['source'] for n in g['nodes']}
        self.assertEqual(src['bot:/start'], 'bot')
        self.assertEqual(src['web:event_detail'], 'web')
        cross = {(x['from'], x['to']) for x in g['edges'] if x['cross']}
        self.assertEqual(cross, {('bot:кнопка: Подать заявку', 'web:event_detail')})

    def test_session_split_depends_on_gap(self):
        """REQ-STAT-003: пример пользователя — заявка сегодня, оценка через 3 дня."""
        bot(self.u, '/start', 0); bot(self.u, 'apply:5', 1, kind='callback', button='Подать заявку')
        three_days = 3 * 24 * 60
        bot(self.u, 'rate:5', three_days, kind='callback', button='5'); bot(self.u, 'спасибо', three_days + 1)
        jg.update_new_logs()
        period = (T0.date(), T0.date() + datetime.timedelta(days=4))
        g = jg.graph_data([], [], *period, gap_min=24 * 60)
        self.assertEqual(g['sessions'], 2)
        self.assertEqual(g['gap_min'], 24 * 60)
        e = edges(g)
        self.assertEqual(e[(ENTRY, 'bot:/start')], 1)
        self.assertEqual(e[(ENTRY, 'bot:кнопка: 5')], 1)
        self.assertEqual(e[('bot:кнопка: Подать заявку', EXIT)], 1)
        self.assertNotIn(('bot:кнопка: Подать заявку', 'bot:кнопка: 5'), e)
        g = jg.graph_data([], [], *period, gap_min=5 * 24 * 60)
        self.assertEqual(g['sessions'], 1)
        self.assertEqual(edges(g)[('bot:кнопка: Подать заявку', 'bot:кнопка: 5')], 1)

    def test_default_gap_from_const(self):
        web(self.u, 'a', 0); web(self.u, 'b', 31)
        jg.update_new_logs()
        g = jg.graph_data([], [], *DAY)
        self.assertEqual(g['gap_min'], 30)
        self.assertEqual(g['sessions'], 2)
        self.assertEqual(jg.graph_data([], [], *DAY, gap_min=60)['sessions'], 1)

    def test_role_and_source_filters(self):
        m = f.make_manager()
        web(self.u, 'a', 0); web(self.u, 'b', 1); bot(self.u, '/start', 2); web(self.u, 'c', 3)
        web(m, 'x', 0); web(m, 'y', 1)
        jg.update_new_logs()
        steps = lambda g: {k for k in edges(g) if ENTRY not in k and EXIT not in k}
        self.assertEqual(steps(jg.graph_data(['volunteer'], ['web'], *DAY)), {('web:a', 'web:b')})
        self.assertEqual(len(steps(jg.graph_data(['volunteer'], ['web', 'bot'], *DAY))), 3)
        self.assertEqual(len(steps(jg.graph_data([], [], *DAY))), 4)
        self.assertEqual(steps(jg.graph_data(['manager'], [], *DAY)), {('web:x', 'web:y')})

    def test_cache_invalidated_by_new_logs(self):
        web(self.u, 'a', 0); web(self.u, 'b', 1)
        jg.update_new_logs()
        self.assertEqual(jg.graph_data([], [], *DAY)['sessions'], 1)
        web(self.u, 'c', 200)
        jg.update_new_logs()
        self.assertEqual(jg.graph_data([], [], *DAY)['sessions'], 2)

    def test_truncated_when_too_many_steps(self):
        for i in range(5):
            web(self.u, f's{i}', i)
        jg.update_new_logs()
        with mock.patch.object(jg, 'MAX_STEPS', 3):
            g = jg.graph_data([], [], *DAY)
        self.assertTrue(g['truncated'])
        self.assertFalse(jg.graph_data([], [], *DAY)['truncated'])

    def test_parse_gap(self):
        self.assertEqual(jg.parse_gap('60'), 60)
        self.assertEqual(jg.parse_gap(''), 30)
        self.assertEqual(jg.parse_gap('abc'), 30)
        self.assertEqual(jg.parse_gap('0'), 30)


class JourneyPersonTests(GraphTestCase):
    """REQ-STAT-002/003: путь человека — сессии с шагами под выбранный порог."""

    def test_person_sessions(self):
        u = f.make_user()
        bot(u, '/start', 0); web(u, 'event_detail', 1)
        bot(u, 'rate:5', 3 * 24 * 60, kind='callback', button='5')
        jg.update_new_logs()
        period = (T0.date(), T0.date() + datetime.timedelta(days=4))
        p = jg.person_sessions(u.pk, *period, gap_min=24 * 60)
        self.assertEqual(len(p['sessions']), 2)
        self.assertEqual([s['step'] for s in p['sessions'][0]['steps']], ['/start', 'event_detail'])
        self.assertEqual([s['source'] for s in p['sessions'][0]['steps']], ['bot', 'web'])
        self.assertIn('start', p['sessions'][0])
        self.assertEqual(len(jg.person_sessions(u.pk, *period, gap_min=7 * 24 * 60)['sessions']), 1)


@override_settings(ANALYTICS_ADMIN_TG_IDS=['777'])
class JourneyViewTests(GraphTestCase):
    def setUp(self):
        super().setUp()
        self.admin = f.make_manager(telegram_id='777')
        self.u = f.make_user()
        web(self.u, 'a', 0); web(self.u, 'b', 1)

    def test_access(self):
        self.client.force_login(f.make_manager())
        for name in ('analytics_journeys', 'analytics_journey_data', 'analytics_journey_person'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403)
        self.assertEqual(self.client.post(reverse('analytics_journey_refresh')).status_code, 403)

    def test_page_and_links(self):
        self.client.force_login(self.admin)
        r = self.client.get(reverse('analytics_journeys'))
        self.assertEqual(r.status_code, 200)
        for marker in ('data-journey-graph', 'data-jg-fullscreen', 'data-chip-select', 'name="gap"',
                       'data-select-remote="users"', 'Telegram-бот'):
            self.assertContains(r, marker)
        url = reverse('analytics_journeys')
        self.assertContains(self.client.get(reverse('analytics_dashboard')), url)
        self.assertContains(self.client.get(reverse('tech_special')), url)

    def test_refresh_and_json(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('analytics_journey_refresh')).status_code, 405)
        self.assertTrue(self.client.post(reverse('analytics_journey_refresh')).json()['ok'])
        d = self.client.get(reverse('analytics_journey_data'), {'role': 'volunteer', 'source': 'web', 'gap': '60'}).json()
        self.assertEqual(d['gap_min'], 60)
        self.assertEqual(edges(d)[('web:a', 'web:b')], 1)
        self.assertEqual(edges(d)[(ENTRY, 'web:a')], 1)
        p = self.client.get(reverse('analytics_journey_person'), {'user': self.u.pk}).json()
        self.assertEqual(len(p['sessions']), 1)
        self.assertEqual(len(p['sessions'][0]['steps']), 2)
        self.assertEqual(self.client.get(reverse('analytics_journey_person')).json()['sessions'], [])

    def test_management_command(self):
        out = StringIO()
        call_command('journey_graph_update', stdout=out)
        self.assertIn('Обработано событий', out.getvalue())
        self.assertEqual(JourneyStep.objects.count(), 2)
