"""Доступ к данным: проверки портов прода с тестового стенда (`PortHealthCheck`, REQ-ADM-003)."""
from blog.models import PortHealthCheck
from ._base import logger


def port_checks_qs():
    return PortHealthCheck.objects.all()


def create_port_checks(rows):
    """rows — список dict с полями PortHealthCheck. Технический мониторинг: без аудита по каждой строке."""
    objs = PortHealthCheck.objects.bulk_create([PortHealthCheck(**r) for r in rows])
    failed = [f"{r['port']}:{r['stage']}" for r in rows if not r['ok']]
    if failed:
        logger.info('INSERT port_health_checks: %s проверок, отказы: %s', len(objs), ', '.join(failed))
    return objs


def delete_port_checks_before(moment):
    n, _ = PortHealthCheck.objects.filter(checked_at__lt=moment).delete()
    if n:
        logger.info('DELETE port_health_checks: %s старше %s', n, moment.isoformat())
    return n
