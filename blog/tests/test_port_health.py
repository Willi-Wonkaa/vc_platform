"""REQ-ADM-003: мониторинг портов прода с тестового стенда — проверки, аптайм, страница техадмина."""
from datetime import timedelta
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import PortHealthCheck
from blog.services import port_health
from . import factories as f
from .react_payloads import payload


def _row(port, ok, minutes_ago, stage='ok'):
    row = PortHealthCheck.objects.create(host='prod.example', port=port, ok=ok, stage=stage if not ok else 'ok')
    PortHealthCheck.objects.filter(pk=row.pk).update(checked_at=timezone.now() - timedelta(minutes=minutes_ago))
    return row


@override_settings(PORT_HEALTH_TARGET='prod.example', PORT_HEALTH_PORTS='443,8443')
class PortHealthTests(TestCase):
    def test_command_saves_one_check_per_port(self):
        """REQ-ADM-003: команда проверяет каждый порт и сохраняет результат с этапом отказа."""
        def fake(host, port, timeout=10):
            if port == 443:
                return {'ok': False, 'stage': 'connect', 'error': 'timed out', 'connect_ms': 10000}
            return {'ok': True, 'stage': 'ok', 'http_status': 200, 'connect_ms': 30, 'tls_ms': 80, 'total_ms': 400}
        with mock.patch.object(port_health, 'probe_port', side_effect=fake):
            call_command('port_health_check')
        by_port = {r.port: r for r in PortHealthCheck.objects.all()}
        self.assertEqual(set(by_port), {443, 8443})
        self.assertFalse(by_port[443].ok)
        self.assertEqual(by_port[443].stage, 'connect')
        self.assertTrue(by_port[8443].ok)
        self.assertEqual(by_port[8443].http_status, 200)

    @override_settings(PORT_HEALTH_TARGET='')
    def test_command_does_nothing_without_target(self):
        """REQ-ADM-003: на проде цель не задана — проверок нет."""
        with mock.patch.object(port_health, 'probe_port') as probe:
            call_command('port_health_check')
        probe.assert_not_called()
        self.assertFalse(PortHealthCheck.objects.exists())

    def test_uptime_and_current_state(self):
        """REQ-ADM-003: аптайм — доля живых проверок за период; текущее состояние — по последней."""
        for m in range(4):
            _row(443, ok=(m != 0), minutes_ago=m)   # последняя (0 мин назад) — отказ
        summary = {p['port']: p for p in port_health.summary()}
        self.assertFalse(summary[443]['alive'])
        self.assertEqual(summary[443]['uptime']['1h'], 75.0)
        self.assertIsNone(summary[8443]['alive'])  # проверок ещё не было

    def test_old_checks_are_pruned(self):
        """REQ-ADM-003: храним 30 дней."""
        _row(443, ok=True, minutes_ago=60 * 24 * 31)
        _row(443, ok=True, minutes_ago=1)
        port_health.prune()
        self.assertEqual(PortHealthCheck.objects.count(), 1)

    def test_page_only_for_tech_admin(self):
        """REQ-ADM-003: страница «Порты прода» — только техадмину."""
        _row(443, ok=False, minutes_ago=1, stage='tls')
        self.client.force_login(f.make_manager())
        self.assertEqual(self.client.get(reverse('tech_ports')).status_code, 403)
        admin = f.make_user()
        with self.settings(ANALYTICS_ADMIN_TG_IDS=[str(admin.telegram_id)]):
            self.client.force_login(admin)
            page = self.client.get(reverse('tech_ports'))
        port = next(row for row in payload(self, page)['ports'] if row['id'] == 443)
        self.assertIs(port['alive'], False)
