"""REQ-ADM-003: мониторинг портов прода с тестового стенда.

Проверка — не пинг, а путь пользователя, по этапам, с замером каждого:
DNS → TCP-соединение → TLS (с проверкой сертификата) → `/healthz/` (`{"status": "ok"}`: сайт и БД
живы) → `/login/` (страница действительно отрисована). Порт 80 отдаёт страницу-переключатель
портов (deploy.md) — проверяется она. Отказ записывается с этапом, где оборвалось.

Цель — `settings.PORT_HEALTH_TARGET` (домен прода, задаётся в .env стенда; на проде пусто),
порты — `settings.PORT_HEALTH_PORTS`. Запуск — `manage.py port_health_check` раз в минуту
(systemd-таймер vc-port-health на стенде).
"""
import json
import socket
import ssl
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from data_base import data_controller as dc

STAGES = {
    'ok': 'жив',
    'dns': 'не найден адрес (DNS)',
    'connect': 'нет соединения (TCP)',
    'tls': 'не установилось защищённое соединение (TLS)',
    'http': 'сервер ответил ошибкой / не ответил',
    'content': 'ответ пришёл, но не тот',
}
HTTP_PORTS = {80}           # порты без TLS
PICKER_MARKER = 'Открываем Волонтёрский центр'
LOGIN_MARKER = 'csrfmiddlewaretoken'
RETENTION = timedelta(days=30)
TIMEOUT = 10


def target():
    return (getattr(settings, 'PORT_HEALTH_TARGET', '') or '').strip()


def ports():
    raw = getattr(settings, 'PORT_HEALTH_PORTS', '') or '80,443,8443,587,53'
    return [int(p) for p in str(raw).replace(' ', '').split(',') if p.isdigit()]


def _ms(start):
    return int((time.monotonic() - start) * 1000)


def _http_get(sock, host, port, path, timeout):
    """GET по уже открытому сокету; (status, body) — тело до 256 КБ."""
    host_header = host if port in (80, 443) else f'{host}:{port}'
    sock.settimeout(timeout)
    sock.sendall((f'GET {path} HTTP/1.1\r\nHost: {host_header}\r\nUser-Agent: vc-port-health/1\r\n'
                  'Accept: */*\r\nConnection: close\r\n\r\n').encode())
    data = b''
    while len(data) < 262144:
        chunk = sock.recv(65536)
        if not chunk:
            break
        data += chunk
    head, _, body = data.partition(b'\r\n\r\n')
    status_line = head.split(b'\r\n', 1)[0].decode('latin-1', 'replace')
    try:
        status = int(status_line.split()[1])
    except (IndexError, ValueError):
        status = 0
    if b'transfer-encoding: chunked' in head.lower():
        body = _dechunk(body)
    return status, body.decode('utf-8', 'replace')


def _dechunk(body):
    out, rest = b'', body
    while rest:
        size_line, _, rest = rest.partition(b'\r\n')
        try:
            size = int(size_line.split(b';')[0], 16)
        except ValueError:
            break
        if size == 0:
            break
        out, rest = out + rest[:size], rest[size + 2:]
    return out


def _open(host, port, addr, timeout, result):
    """TCP (+ TLS) до адреса; заполняет connect_ms/tls_ms. Исключение — с этапом в result['stage']."""
    start = time.monotonic()
    result['stage'] = 'connect'
    raw = socket.create_connection((addr, port), timeout=timeout)
    result['connect_ms'] = _ms(start)
    if port in HTTP_PORTS:
        return raw
    result['stage'] = 'tls'
    start = time.monotonic()
    ctx = ssl.create_default_context()
    sock = ctx.wrap_socket(raw, server_hostname=host)
    result['tls_ms'] = _ms(start)
    return sock


def probe_port(host, port, timeout=TIMEOUT):
    """Одна проверка порта. Возвращает dict полей PortHealthCheck (без host/port)."""
    result = {'ok': False, 'stage': 'dns', 'http_status': None, 'error': ''}
    started = time.monotonic()
    try:
        t = time.monotonic()
        addr = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)[0][4][0]
        result['dns_ms'] = _ms(t)
        checks = ([('/', PICKER_MARKER)] if port in HTTP_PORTS
                  else [('/healthz/', None), ('/login/', LOGIN_MARKER)])
        for path, marker in checks:
            sock = _open(host, port, addr, timeout, result)
            try:
                result['stage'] = 'http'
                status, body = _http_get(sock, host, port, path, timeout)
            finally:
                sock.close()
            result['http_status'] = status
            if status != 200:
                result['error'] = f'{path}: HTTP {status}'
                return _finish(result, started)
            result['stage'] = 'content'
            if marker is None:
                try:
                    healthy = json.loads(body).get('status') == 'ok'
                except ValueError:
                    healthy = False
                if not healthy:
                    result['error'] = f'{path}: {body[:120]}'
                    return _finish(result, started)
            elif marker not in body:
                result['error'] = f'{path}: нет «{marker}» в ответе'
                return _finish(result, started)
        result.update(ok=True, stage='ok')
    except Exception as exc:  # noqa: BLE001 — любой сбой сети = отказ на текущем этапе
        result['error'] = f'{type(exc).__name__}: {exc}'[:300]
    return _finish(result, started)


def _finish(result, started):
    result['total_ms'] = _ms(started)
    return result


def run_checks():
    """Проверить все порты параллельно и сохранить. Без цели — ничего (прод)."""
    host = target()
    if not host:
        return []
    port_list = ports()
    with ThreadPoolExecutor(max_workers=len(port_list) or 1) as pool:
        results = list(pool.map(lambda p: (p, probe_port(host, p)), port_list))
    rows = [{'host': host, 'port': p, 'error': '', 'http_status': None, **r} for p, r in results]
    dc.create_port_checks(rows)
    return rows


def prune():
    return dc.delete_port_checks_before(timezone.now() - RETENTION)


# --- Отчёт ---------------------------------------------------------------------------

PERIODS = {'1h': timedelta(hours=1), '24h': timedelta(hours=24), '7d': timedelta(days=7)}


def _uptime(qs):
    total = qs.count()
    return round(qs.filter(ok=True).count() * 100 / total, 1) if total else None


def summary(now=None):
    """По каждому порту: alive (None — проверок нет), с какого момента это состояние, аптайм за
    1 ч / 24 ч / 7 дн, причины отказов за сутки, почасовая лента за сутки, смены состояния за 7 дней."""
    now = now or timezone.now()
    out = []
    for port in ports():
        qs = dc.port_checks_qs().filter(port=port)
        last = qs.order_by('-checked_at').first()
        item = {'port': port, 'alive': None, 'last': last, 'since': None,
                'uptime': {k: _uptime(qs.filter(checked_at__gte=now - d)) for k, d in PERIODS.items()},
                'fail_stages': [], 'hours': [], 'changes': []}
        if last:
            item['alive'] = last.ok
            item['stage_label'] = STAGES.get(last.stage, last.stage)
            flip = qs.filter(ok=not last.ok, checked_at__lt=last.checked_at).order_by('-checked_at').first()
            first_same = (qs.filter(checked_at__gt=flip.checked_at) if flip else qs).order_by('checked_at').first()
            item['since'] = first_same.checked_at if first_same else last.checked_at
            day = qs.filter(checked_at__gte=now - PERIODS['24h'])
            stages = {}
            for st in day.filter(ok=False).values_list('stage', flat=True):
                stages[st] = stages.get(st, 0) + 1
            item['fail_stages'] = [{'stage': s, 'label': STAGES.get(s, s), 'n': n}
                                   for s, n in sorted(stages.items(), key=lambda x: -x[1])]
            item['hours'] = _hours(day, now)
            item['changes'] = _changes(qs.filter(checked_at__gte=now - PERIODS['7d']))
        out.append(item)
    return out


def _hours(qs, now):
    """24 часовых ячейки: доля живых проверок (None — проверок не было)."""
    start = (now - timedelta(hours=23)).replace(minute=0, second=0, microsecond=0)
    buckets = {}
    for checked_at, ok in qs.values_list('checked_at', 'ok'):
        key = timezone.localtime(checked_at).replace(minute=0, second=0, microsecond=0)
        n, good = buckets.get(key, (0, 0))
        buckets[key] = (n + 1, good + (1 if ok else 0))
    hours = []
    for i in range(24):
        hour = timezone.localtime(start + timedelta(hours=i)).replace(minute=0, second=0, microsecond=0)
        n, good = buckets.get(hour, (0, 0))
        hours.append({'hour': hour, 'pct': round(good * 100 / n) if n else None, 'n': n})
    return hours


def _changes(qs):
    """Смены состояния (последние 50): когда порт пропал / вернулся и на каком этапе ломался."""
    changes, prev = [], None
    for row in qs.order_by('checked_at').only('ok', 'stage', 'checked_at'):
        if prev is None or row.ok != prev:
            changes.append({'at': row.checked_at, 'ok': row.ok, 'stage': STAGES.get(row.stage, row.stage)})
            prev = row.ok
    return list(reversed(changes))[:50]
