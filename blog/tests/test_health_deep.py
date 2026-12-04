"""REQ-ADM-006: глубокий хелсчек от имени тестового пользователя и красные оповещения в техбот."""
import json
import os
import tempfile
from datetime import timedelta
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import InteractionLog, OpsEvent, PortHealthCheck, User, WebSession
from blog.services import health_alerts, port_health
from data_base import data_controller as dc
from . import factories as f
from .react_payloads import payload

LOGIN_PAGE = '<form><input name="csrfmiddlewaretoken" value="tok123"><input name="password"></form>'
CABINET = '<h1>Здравствуйте, Мониторинг Тест</h1>'
GUEST_HOME = '<h1>Открытые мероприятия</h1> авторизуйтесь'
EVENTS = '<h1>Мероприятия</h1>'


class FakeSite:
    """Имитация сайта для _request: вход ставит sessionid, ЛК и список требуют сессию."""

    def __init__(self, valid_session='good', cabinet_body=CABINET, slow=None):
        self.valid_session = valid_session
        self.cabinet_body = cabinet_body
        self.slow = slow or {}
        self.calls = []

    def __call__(self, host, port, addr, method, path, cookies=None, data=None, timeout=10):
        cookies = cookies or {}
        self.calls.append((method, path))
        ms = self.slow.get((method, path), 50)
        authed = cookies.get('sessionid') == self.valid_session
        if path == '/login/' and method == 'GET':
            return 200, {'set-cookie': ['csrftoken=c1; Path=/']}, LOGIN_PAGE, ms
        if path == '/login/' and method == 'POST':
            if data.get('password') == 'secret' and data.get('csrfmiddlewaretoken') == 'tok123':
                return 302, {'location': ['/'], 'set-cookie': [f'sessionid={self.valid_session}; Path=/; HttpOnly']}, '', ms
            return 200, {}, LOGIN_PAGE, ms
        if path == '/':
            return 200, {}, (self.cabinet_body if authed else GUEST_HOME), ms
        if path == '/events/':
            if not authed:
                return 302, {'location': ['/login/?next=/events/']}, '', ms
            return 200, {}, EVENTS, ms
        return 404, {}, '', ms


class ScenarioBase(TestCase):
    def setUp(self):
        fd, self.session_file = tempfile.mkstemp(suffix='.json')
        os.close(fd)
        os.remove(self.session_file)
        self.override = override_settings(HEALTH_USER_LOGIN='health', HEALTH_USER_PASSWORD='secret',
                                          HEALTH_USER_NAME='Мониторинг', HEALTH_SESSION_FILE=self.session_file)
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        if os.path.exists(self.session_file):
            os.remove(self.session_file)

    def run_scenario(self, site, port=443):
        result = {'ok': True, 'stage': 'ok', 'error': ''}
        with mock.patch.object(port_health, '_request', side_effect=site):
            port_health.user_scenario('prod.example', port, '1.2.3.4', 10, result)
        return result


class UserScenarioTests(ScenarioBase):
    def test_success_logs_in_and_measures_steps(self):
        """REQ-ADM-006: вход → ЛК → мероприятия, время каждого шага."""
        r = self.run_scenario(FakeSite())
        self.assertTrue(r['ok'], r)
        self.assertEqual(r['stage'], 'ok')
        self.assertIsNotNone(r['login_ms'])
        self.assertEqual(r['cabinet_ms'], 50)
        self.assertEqual(r['events_ms'], 50)
        self.assertFalse(r['slow'])

    def test_session_is_reused_without_new_login(self):
        """REQ-ADM-006: сессия хранится между проверками — второй раз вход не нужен."""
        self.run_scenario(FakeSite())
        site = FakeSite()
        r = self.run_scenario(site)
        self.assertTrue(r['ok'])
        self.assertNotIn(('POST', '/login/'), site.calls)
        self.assertIsNone(r['login_ms'])

    def test_expired_session_relogins(self):
        """REQ-ADM-006: протухшая сессия (ЛК гостевой) → повторный вход и успех."""
        self.run_scenario(FakeSite(valid_session='old'))
        site = FakeSite(valid_session='new')
        r = self.run_scenario(site)
        self.assertTrue(r['ok'], r)
        self.assertIn(('POST', '/login/'), site.calls)
        with open(self.session_file, encoding='utf-8') as fh:
            self.assertEqual(json.load(fh)['443']['sessionid'], 'new')

    def test_login_page_instead_of_cabinet_fails_cabinet(self):
        """REQ-ADM-006: после входа ЛК показывает не то (гостевая/логин) → отказ этапа cabinet."""
        r = self.run_scenario(FakeSite(cabinet_body=LOGIN_PAGE))
        self.assertFalse(r['ok'])
        self.assertEqual(r['stage'], 'cabinet')

    def test_wrong_password_fails_login(self):
        """REQ-ADM-006: неверный пароль → отказ этапа login."""
        with self.settings(HEALTH_USER_PASSWORD='bad'):
            r = self.run_scenario(FakeSite())
        self.assertFalse(r['ok'])
        self.assertEqual(r['stage'], 'login')

    def test_slow_step_is_alive_but_slow(self):
        """REQ-ADM-006: шаг дольше 3 с — жив, но медленно."""
        r = self.run_scenario(FakeSite(slow={('GET', '/events/'): 4200}))
        self.assertTrue(r['ok'])
        self.assertTrue(r['slow'])
        self.assertEqual(r['events_ms'], 4200)

    def test_cookie_parsing(self):
        jar = {'a': '1'}
        port_health._store_cookies(jar, {'set-cookie': ['sessionid=xyz; Path=/; HttpOnly', 'a=""; Max-Age=0; Path=/']})
        self.assertEqual(jar, {'sessionid': 'xyz'})


class ServiceUserTests(TestCase):
    def test_create_health_user_command(self):
        """REQ-ADM-006: команда создаёт/обновляет служебного волонтёра."""
        call_command('create_health_user', '--login', 'health', '--password', 'first-password-1')
        call_command('create_health_user', '--login', 'health', '--password', 'second-password-2')
        user = User.objects.get(login='health')
        self.assertTrue(user.is_service)
        self.assertTrue(user.check_password('second-password-2'))
        self.assertFalse(user.notify_new_events)
        self.assertEqual(User.objects.filter(is_service=True).count(), 1)

    def _service_user(self):
        return dc.upsert_service_user('health', 'pw', 'Мониторинг', 'Тест')

    def test_service_user_not_in_activity_login_analytics(self):
        """REQ-ADM-006: действия служебного пользователя не идут в поток/граф путей, вход — не в техбот."""
        user = self._service_user()
        self.client.post(reverse('login'), {'login': 'health', 'password': 'pw'})
        self.client.get(reverse('dashboard'))
        self.client.get(reverse('event_list'))
        self.assertFalse(InteractionLog.objects.filter(user=user).exists())
        self.assertFalse(OpsEvent.objects.filter(kind__in=('login', 'ip')).exists())
        self.assertFalse(WebSession.objects.filter(user=user).exists())

    def test_monitor_guest_requests_not_logged(self):
        """REQ-ADM-006: гостевые запросы монитора (User-Agent vc-port-health) не пишутся в поток."""
        self.client.get(reverse('login'), HTTP_USER_AGENT=port_health.USER_AGENT)
        self.assertFalse(InteractionLog.objects.exists())

    def test_regular_user_still_logged(self):
        self.client.force_login(f.make_user())
        self.client.get(reverse('event_list'))
        self.assertTrue(InteractionLog.objects.exists())

    def test_service_user_excluded_from_user_lists(self):
        """REQ-ADM-006: служебный не попадает в списки/статистику/рассылки."""
        user = self._service_user()
        regular = f.make_user()
        ids = set(dc.users_qs().values_list('pk', flat=True))
        self.assertIn(regular.pk, ids)
        self.assertNotIn(user.pk, ids)
        self.assertNotIn(user.pk, set(dc.users_ranked_qs().values_list('pk', flat=True)))


def _check(port, ok, minutes_ago, stage='ok', slow=False, alert=''):
    row = PortHealthCheck.objects.create(host='prod.example', port=port, ok=ok, stage=stage if not ok else 'ok',
                                         slow=slow, alert=alert)
    PortHealthCheck.objects.filter(pk=row.pk).update(checked_at=timezone.now() - timedelta(minutes=minutes_ago))
    return row


@override_settings(PORT_HEALTH_TARGET='prod.example', PORT_HEALTH_PORTS='443')
class AlertTests(TestCase):
    def run_once(self, result):
        sent = []
        with mock.patch.object(port_health, 'probe_port', return_value=result), \
                mock.patch.object(health_alerts, 'deliver', side_effect=lambda text, payload=None: sent.append(text) or True):
            port_health.run_checks()
        return sent

    DOWN = {'ok': False, 'stage': 'connect', 'error': 'timed out'}
    UP = {'ok': True, 'stage': 'ok', 'http_status': 200}

    def test_green_checks_send_nothing(self):
        """REQ-ADM-006: зелёные проверки не шлются."""
        _check(443, True, 1)
        self.assertEqual(self.run_once(self.UP), [])

    def test_single_failure_is_not_alerted(self):
        """REQ-ADM-006: разовый отказ не дёргает."""
        _check(443, True, 1)
        self.assertEqual(self.run_once(self.DOWN), [])

    def test_two_failures_alert_once(self):
        """REQ-ADM-006: два отказа подряд → одно красное оповещение, дальше — тишина."""
        _check(443, True, 3)
        first_fail = _check(443, False, 1, stage='connect')
        sent = self.run_once(self.DOWN)
        self.assertEqual(len(sent), 1)
        self.assertIn('🔴 Порт 443: не жив — нет соединения (TCP) с '
                      + timezone.localtime(PortHealthCheck.objects.get(pk=first_fail.pk).checked_at).strftime('%H:%M'),
                      sent[0])
        self.assertEqual(PortHealthCheck.objects.order_by('-checked_at', '-pk').first().alert, 'down')
        self.assertEqual(self.run_once(self.DOWN), [])

    def test_undelivered_alert_is_retried(self):
        _check(443, False, 2, stage='connect')
        with mock.patch.object(port_health, 'probe_port', return_value=self.DOWN), \
                mock.patch.object(health_alerts, 'deliver', return_value=False):
            port_health.run_checks()
        self.assertFalse(PortHealthCheck.objects.exclude(alert='').exists())
        self.assertEqual(len(self.run_once(self.DOWN)), 1)

    def test_recovery_with_duration(self):
        """REQ-ADM-006: восстановление после падения — «снова жив (лежал N мин)»."""
        _check(443, True, 10)
        _check(443, False, 7, stage='tls')
        _check(443, False, 6, stage='tls', alert='down')
        _check(443, False, 1, stage='tls')
        sent = self.run_once(self.UP)
        self.assertEqual(len(sent), 1)
        self.assertIn('🟢 Порт 443 снова жив (лежал 7 мин)', sent[0])
        self.assertEqual(self.run_once(self.UP), [])

    def test_recovery_without_alerted_fall_is_silent(self):
        _check(443, False, 1, stage='tls')
        self.assertEqual(self.run_once(self.UP), [])

    def test_slow_alert_rate_limited(self):
        """REQ-ADM-006: «медленно» — после двух медленных подряд и не чаще раза в 30 мин."""
        slow = {**self.UP, 'slow': True, 'events_ms': 4200}
        _check(443, True, 1, slow=True)
        sent = self.run_once(slow)
        self.assertEqual(len(sent), 1)
        self.assertTrue(sent[0].startswith('🟠 Порт 443: жив, но медленно'))
        self.assertEqual(self.run_once(slow), [])


@override_settings(PORT_HEALTH_TARGET='prod.example', PORT_HEALTH_PORTS='80,443,8443',
                   HEALTH_INGEST_SECRET='s3', OPS_BOT_TOKEN='123:ABC', TG_API_URL='https://tg.example',
                   HEALTH_ALERT_CHAT_IDS=['111', '222'])
class DeliveryTests(TestCase):
    def test_prod_ingest_first(self):
        """REQ-ADM-006: сначала — на прод (секрет в заголовке), Telegram напрямую не трогаем."""
        with mock.patch.object(health_alerts, '_post_json', return_value=(200, {'ok': True})) as post:
            self.assertTrue(health_alerts.deliver('🔴 x'))
        url, body, headers = post.call_args[0][:3]
        self.assertEqual(url, 'https://prod.example/tech/health-ingest/')
        self.assertEqual(headers['X-Health-Secret'], 's3')
        self.assertEqual(post.call_count, 1)

    def test_fallback_to_telegram_when_prod_down(self):
        """REQ-ADM-006: прод не принял ни на одном https-порту → sendMessage через TG_API_URL в чаты стенда."""
        calls = []

        def fake(url, body, headers, timeout=5):
            calls.append(url)
            if 'health-ingest' in url:
                raise OSError('down')
            return 200, {'ok': True}
        with mock.patch.object(health_alerts, '_post_json', side_effect=fake):
            self.assertTrue(health_alerts.deliver('🔴 x'))
        self.assertEqual(calls[:2], ['https://prod.example/tech/health-ingest/',
                                     'https://prod.example:8443/tech/health-ingest/'])
        self.assertEqual(calls[2:], ['https://tg.example/bot123:ABC/sendMessage'] * 2)

    def test_nothing_delivered_returns_false(self):
        with mock.patch.object(health_alerts, '_post_json', side_effect=OSError('no net')):
            self.assertFalse(health_alerts.deliver('🔴 x'))


@override_settings(HEALTH_INGEST_SECRET='s3')
class IngestTests(TestCase):
    URL = '/tech/health-ingest/'

    def test_wrong_secret_403(self):
        """REQ-ADM-006: эндпоинт приёма — неверный секрет 403."""
        r = self.client.post(self.URL, json.dumps({'text': 'x'}), content_type='application/json',
                             HTTP_X_HEALTH_SECRET='nope')
        self.assertEqual(r.status_code, 403)
        self.assertFalse(OpsEvent.objects.exists())

    @override_settings(HEALTH_INGEST_SECRET='')
    def test_disabled_without_secret(self):
        r = self.client.post(self.URL, json.dumps({'text': 'x'}), content_type='application/json',
                             HTTP_X_HEALTH_SECRET='')
        self.assertEqual(r.status_code, 403)

    def test_accepts_and_writes_health_event(self):
        r = self.client.post(self.URL, json.dumps({'text': '🔴 Порт 443: не жив'}), content_type='application/json',
                             HTTP_X_HEALTH_SECRET='s3')
        self.assertEqual(r.status_code, 200)
        event = OpsEvent.objects.get()
        self.assertEqual(event.kind, 'health')
        self.assertEqual(event.text, '🔴 Порт 443: не жив')
        self.assertFalse(InteractionLog.objects.exists())

    def test_health_topic_off_not_delivered(self):
        """REQ-ADM-006: тема «Хелсчеки» выключена → подписчику не приходит."""
        from blog.models import OpsSubscriber
        from ops_bot import sender
        on = OpsSubscriber.objects.create(telegram_id='1', username='on')
        OpsSubscriber.objects.create(telegram_id='2', username='off', topics={'health': False})
        self.assertEqual([s.pk for s in sender._subscribers('health')], [on.pk])


class HttpParsingTests(TestCase):
    def test_http_parses_headers_and_sends_post(self):
        """REQ-ADM-006: POST с телом и разбор Set-Cookie/Location по сырому сокету."""
        class Sock:
            sent = b''
            chunks = [b'HTTP/1.1 302 Found\r\nLocation: /\r\nSet-Cookie: sessionid=abc; Path=/\r\n'
                      b'Set-Cookie: csrftoken=c2; Path=/\r\n\r\n', b'']

            def settimeout(self, t):
                pass

            def sendall(self, data):
                Sock.sent += data

            def recv(self, n):
                return Sock.chunks.pop(0)
        status, headers, body = port_health._http(Sock(), 'prod.example', 8443, 'POST', '/login/', 5,
                                                  {'Origin': 'https://prod.example:8443'}, b'a=1')
        self.assertEqual(status, 302)
        self.assertEqual(headers['location'], ['/'])
        self.assertEqual(len(headers['set-cookie']), 2)
        self.assertIn(b'Host: prod.example:8443\r\n', Sock.sent)
        self.assertIn(b'Content-Length: 3\r\n', Sock.sent)
        self.assertTrue(Sock.sent.endswith(b'\r\n\r\na=1'))


@override_settings(PORT_HEALTH_TARGET='prod.example', PORT_HEALTH_PORTS='443')
class PageStepsTests(TestCase):
    def test_page_shows_steps_and_slow(self):
        """REQ-ADM-006: на /tech/ports/ — шаги сценария, их время и «медленно»."""
        row = _check(443, True, 1, slow=True)
        PortHealthCheck.objects.filter(pk=row.pk).update(cabinet_ms=120, events_ms=4200)
        admin = f.make_user()
        with self.settings(ANALYTICS_ADMIN_TG_IDS=[str(admin.telegram_id)]):
            self.client.force_login(admin)
            page = self.client.get(reverse('tech_ports'))
        port = next(row for row in payload(self, page)['ports'] if row['id'] == 443)
        steps = {step['label']: step for step in port['steps']}
        self.assertTrue(port['last']['slow'])
        self.assertEqual(steps['ЛК']['ms'], 120)
        self.assertEqual(steps['мероприятия']['ms'], 4200)
        self.assertTrue(steps['мероприятия']['slow'])
