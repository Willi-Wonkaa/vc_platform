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


def recent_port_checks(port, limit=1):
    """Последние проверки порта (свежие первыми) — для решения об оповещении (REQ-ADM-006)."""
    return list(PortHealthCheck.objects.filter(port=port).order_by('-checked_at', '-pk')[:limit])


def last_port_alert(port, kinds):
    """Последняя проверка порта, по которой было отправлено оповещение одного из видов."""
    return PortHealthCheck.objects.filter(port=port, alert__in=kinds).order_by('-checked_at', '-pk').first()


def port_down_since(port, before=None):
    """Начало текущей (или предшествующей `before`) серии отказов: первая проверка после последней живой."""
    qs = PortHealthCheck.objects.filter(port=port)
    if before is not None:
        qs = qs.filter(checked_at__lte=before)
    last_ok = qs.filter(ok=True).order_by('-checked_at').first()
    fails = qs.filter(ok=False)
    if last_ok:
        fails = fails.filter(checked_at__gt=last_ok.checked_at)
    first = fails.order_by('checked_at').first()
    return first.checked_at if first else None
