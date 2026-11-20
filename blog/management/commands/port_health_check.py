"""REQ-ADM-003: проверить все порты прода (раз в минуту, таймер vc-port-health на стенде)."""
from django.core.management.base import BaseCommand

from blog.services import port_health


class Command(BaseCommand):
    help = 'Проверка портов прода с тестового стенда: DNS → TCP → TLS → /healthz/ → /login/.'

    def handle(self, *args, **options):
        rows = port_health.run_checks()
        if not rows:
            self.stdout.write('PORT_HEALTH_TARGET не задан — проверки не выполняются.')
            return
        port_health.prune()
        for r in rows:
            self.stdout.write(f"{r['port']}: {'жив' if r['ok'] else 'НЕ ЖИВ — ' + port_health.STAGES[r['stage']]}"
                              f" ({r.get('total_ms')} мс){' ' + r['error'] if r.get('error') else ''}")
