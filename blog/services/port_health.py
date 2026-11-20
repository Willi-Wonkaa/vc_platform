"""REQ-ADM-003: мониторинг портов прода с тестового стенда.

Проверка — не пинг, а путь пользователя, по этапам, с замером каждого:
DNS → TCP-соединение → TLS (с проверкой сертификата) → `/healthz/` (`{"status": "ok"}`: сайт и БД
живы) → `/login/` (страница действительно отрисована). Порт 80 отдаёт страницу-переключатель
портов (deploy.md) — проверяется она. Отказ записывается с этапом, где оборвалось.

REQ-ADM-006: на https-портах после этого — сценарий тестового пользователя (вход → ЛК →
список мероприятий) со временем каждого шага; шаг дольше 3 с — «жив, но медленно». Сессия
тестового пользователя хранится в файле стенда (`HEALTH_SESSION_FILE`) и переиспользуется —
вход только при её отсутствии/протухании. Смена состояния порта → красное оповещение
(`blog/services/health_alerts.py`): падение (2 отказа подряд), восстановление, «медленно».

Цель — `settings.PORT_HEALTH_TARGET` (домен прода, задаётся в .env стенда; на проде пусто),
порты — `settings.PORT_HEALTH_PORTS`. Запуск — `manage.py port_health_check` раз в минуту
(systemd-таймер vc-port-health на стенде).
"""
import json
import os
import re
import socket
import ssl
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from urllib.parse import urlencode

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
    'login': 'не удалось войти тестовым пользователем',
    'cabinet': 'не открылся ЛК волонтёра',
    'events': 'не открылся список мероприятий',
}
STEP_LABELS = {'login': 'вход', 'cabinet': 'ЛК', 'events': 'мероприятия'}
SLOW_STEP_MS = 3000          # шаг сценария дольше — «жив, но медленно»
SLOW_ALERT_EVERY = timedelta(minutes=30)
USER_AGENT = 'vc-port-health/2'   # префикс vc-port-health/ — гостевые запросы монитора не пишутся в поток
CABINET_MARKER = 'Здравствуйте'
EVENTS_MARKER = '<h1>Мероприятия</h1>'
CSRF_RE = re.compile(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"')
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


def _host_header(host, port):
    return host if port in (80, 443) else f'{host}:{port}'


def _http_get(sock, host, port, path, timeout):
    """GET по уже открытому сокету; (status, body) — тело до 256 КБ."""
    status, _, body = _http(sock, host, port, 'GET', path, timeout)
    return status, body


def _http(sock, host, port, method, path, timeout, headers=None, payload=b''):
    """Запрос по открытому сокету; (status, {заголовок: [значения]}, body) — тело до 256 КБ."""
    lines = [f'{method} {path} HTTP/1.1', f'Host: {_host_header(host, port)}', f'User-Agent: {USER_AGENT}',
             'Accept: */*', 'Connection: close']
    lines += [f'{k}: {v}' for k, v in (headers or {}).items()]
    if method == 'POST':
        lines.append(f'Content-Length: {len(payload)}')
    sock.settimeout(timeout)
    sock.sendall(('\r\n'.join(lines) + '\r\n\r\n').encode() + payload)
    data = b''
    while len(data) < 262144:
        chunk = sock.recv(65536)
        if not chunk:
            break
        data += chunk
    head, _, body = data.partition(b'\r\n\r\n')
    head_lines = head.decode('latin-1', 'replace').split('\r\n')
    try:
        status = int(head_lines[0].split()[1])
    except (IndexError, ValueError):
        status = 0
    resp_headers = {}
    for line in head_lines[1:]:
        name, sep, value = line.partition(':')
        if sep:
            resp_headers.setdefault(name.strip().lower(), []).append(value.strip())
    if 'chunked' in ','.join(resp_headers.get('transfer-encoding', [])).lower():
        body = _dechunk(body)
    return status, resp_headers, body.decode('utf-8', 'replace')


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
        if port not in HTTP_PORTS and scenario_enabled() and not user_scenario(host, port, addr, timeout, result):
            return _finish(result, started)
        result.update(ok=True, stage='ok')
    except Exception as exc:  # noqa: BLE001 — любой сбой сети = отказ на текущем этапе
        result['error'] = f'{type(exc).__name__}: {exc}'[:300]
    return _finish(result, started)


def _finish(result, started):
    result['total_ms'] = _ms(started)
    return result


# --- REQ-ADM-006: сценарий тестового пользователя -------------------------------------

_session_lock = threading.Lock()


def scenario_enabled():
    return bool(getattr(settings, 'HEALTH_USER_LOGIN', ''))


def _session_file():
    return getattr(settings, 'HEALTH_SESSION_FILE', '') or os.path.join(settings.BASE_DIR, '.port_health_session.json')


def _load_session(port):
    with _session_lock:
        try:
            with open(_session_file(), encoding='utf-8') as fh:
                return dict(json.load(fh).get(str(port)) or {})
        except (OSError, ValueError):
            return {}


def _save_session(port, jar):
    path = _session_file()
    with _session_lock:
        try:
            with open(path, encoding='utf-8') as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            data = {}
        data[str(port)] = jar
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(data, fh)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass


def _store_cookies(jar, headers):
    """Set-Cookie → jar; удалённые (Max-Age=0 / пустое значение) — убрать."""
    for raw in headers.get('set-cookie', []):
        pair, *attrs = [p.strip() for p in raw.split(';')]
        name, _, value = pair.partition('=')
        expired = any(a.lower().replace(' ', '') == 'max-age=0' for a in attrs) or value in ('', '""')
        if expired:
            jar.pop(name, None)
        else:
            jar[name] = value


def _request(host, port, addr, method, path, cookies=None, data=None, timeout=TIMEOUT):
    """Один запрос пользователя на новом соединении: (status, headers, body, мс — вместе с TCP и TLS)."""
    start = time.monotonic()
    sock = _open(host, port, addr, timeout, {})
    headers, payload = {}, b''
    if cookies:
        headers['Cookie'] = '; '.join(f'{k}={v}' for k, v in cookies.items())
    if data is not None:
        origin = f'https://{_host_header(host, port)}'
        payload = urlencode(data).encode()
        headers.update({'Content-Type': 'application/x-www-form-urlencoded', 'Origin': origin,
                        'Referer': f'{origin}/login/'})
    try:
        status, resp_headers, body = _http(sock, host, port, method, path, timeout, headers, payload)
    finally:
        sock.close()
    return status, resp_headers, body, _ms(start)


def _is_cabinet(status, body):
    name = getattr(settings, 'HEALTH_USER_NAME', '') or ''
    return status == 200 and CABINET_MARKER in body and name in body


def _login(host, port, addr, timeout, result):
    """Вход тестовым пользователем: новый jar или None (текст ошибки — в result['error'])."""
    result['stage'] = 'login'
    jar = {}
    status, headers, body, ms_get = _request(host, port, addr, 'GET', '/login/', timeout=timeout)
    _store_cookies(jar, headers)
    token = CSRF_RE.search(body)
    if status != 200 or not token:
        result['error'] = f'/login/: HTTP {status}' if status != 200 else '/login/: нет csrf-токена'
        return None
    status, headers, body, ms_post = _request(
        host, port, addr, 'POST', '/login/', cookies=jar, timeout=timeout,
        data={'csrfmiddlewaretoken': token.group(1), 'login': settings.HEALTH_USER_LOGIN,
              'password': getattr(settings, 'HEALTH_USER_PASSWORD', '')})
    _store_cookies(jar, headers)
    result['login_ms'] = ms_get + ms_post
    location = (headers.get('location') or [''])[0]
    if status not in (301, 302, 303) or '/login' in location:
        result['error'] = f'POST /login/: HTTP {status} — вход не удался'
        return None
    _save_session(port, jar)
    return jar


def user_scenario(host, port, addr, timeout, result):
    """Вход (если сессии нет или она протухла) → ЛК → мероприятия. Заполняет login_ms / cabinet_ms /
    events_ms / slow. False — отказ (ok/stage/error — в result)."""
    result.update(login_ms=None, cabinet_ms=None, events_ms=None, slow=False)

    def fail(stage, error):
        result.update(ok=False, stage=stage, error=error[:300])
        return False

    jar = _load_session(port)
    fresh = False
    if not jar.get(settings.SESSION_COOKIE_NAME):
        jar = _login(host, port, addr, timeout, result)
        if jar is None:
            return fail('login', result.get('error') or 'вход не удался')
        fresh = True
    result['stage'] = 'cabinet'
    status, headers, body, ms = _request(host, port, addr, 'GET', '/', cookies=jar, timeout=timeout)
    if not fresh and not _is_cabinet(status, body):   # сессия протухла — входим заново
        jar = _login(host, port, addr, timeout, result)
        if jar is None:
            return fail('login', result.get('error') or 'вход не удался')
        result['stage'] = 'cabinet'
        status, headers, body, ms = _request(host, port, addr, 'GET', '/', cookies=jar, timeout=timeout)
    result['cabinet_ms'] = ms
    if not _is_cabinet(status, body):
        return fail('cabinet', f'/: HTTP {status}, нет приветствия тестового пользователя (страница входа/гостя?)')
    result['stage'] = 'events'
    status, headers, body, ms = _request(host, port, addr, 'GET', '/events/', cookies=jar, timeout=timeout)
    result['events_ms'] = ms
    if status != 200:
        where = (headers.get('location') or [''])[0]
        return fail('events', f'/events/: HTTP {status}' + (f' → {where}' if where else ''))
    if EVENTS_MARKER not in body:
        return fail('events', '/events/: нет заголовка «Мероприятия»')
    result['slow'] = any((result.get(f'{k}_ms') or 0) > SLOW_STEP_MS for k in STEP_LABELS)
    result.update(stage='ok', error='')
    return True


# --- REQ-ADM-006: красные оповещения при смене состояния --------------------------------

def _duration(delta):
    minutes = max(1, round(delta.total_seconds() / 60))
    return f'{minutes // 60} ч {minutes % 60} мин' if minutes >= 60 else f'{minutes} мин'


def _slowest(row):
    key = max(STEP_LABELS, key=lambda k: row.get(f'{k}_ms') or 0)
    return f'{STEP_LABELS[key]} {(row.get(f"{key}_ms") or 0) / 1000:.1f} с'


def alert_for(row, now=None):
    """Оповещение по новой (ещё не сохранённой) проверке: (вид, текст) или None. Зелёные «всё ок» не шлются.
    down — 2 отказа подряд, падение ещё не сообщено; up — жив после сообщённого падения;
    slow — 2 медленных подряд, не чаще SLOW_ALERT_EVERY."""
    now = now or timezone.now()
    port = row['port']
    last = dc.last_port_alert(port, ('down', 'up'))
    is_down = last is not None and last.alert == 'down'
    prev = dc.recent_port_checks(port, 1)
    prev = prev[0] if prev else None
    if not row['ok']:
        if is_down or prev is None or prev.ok:
            return None
        since = dc.port_down_since(port) or now
        detail = f"\n{row['error']}" if row.get('error') else ''
        return 'down', (f"🔴 Порт {port}: не жив — {STAGES.get(row['stage'], row['stage'])} "
                        f"с {timezone.localtime(since).strftime('%H:%M')}{detail}")
    if is_down:
        since = dc.port_down_since(port, before=last.checked_at) or last.checked_at
        return 'up', f'🟢 Порт {port} снова жив (лежал {_duration(now - since)})'
    if row.get('slow') and prev is not None and prev.ok and prev.slow:
        recent = dc.last_port_alert(port, ('slow',))
        if recent is None or now - recent.checked_at >= SLOW_ALERT_EVERY:
            return 'slow', f'🟠 Порт {port}: жив, но медленно — {_slowest(row)}'
    return None


def _send_alerts(rows):
    """Решить и отправить оповещения; доставленное помечается в проверке (row['alert']),
    недоставленное повторится на следующей проверке."""
    from blog.services import health_alerts
    for row in rows:
        decision = alert_for(row)
        if decision is None:
            continue
        kind, text = decision
        payload = {'type': f'port_{kind}', 'host': row['host'], 'port': row['port'], 'stage': row['stage'],
                   'error': row.get('error', '')}
        if health_alerts.deliver(text, payload):
            row['alert'] = kind


def run_checks():
    """Проверить все порты параллельно и сохранить. Без цели — ничего (прод)."""
    host = target()
    if not host:
        return []
    port_list = ports()
    with ThreadPoolExecutor(max_workers=len(port_list) or 1) as pool:
        results = list(pool.map(lambda p: (p, probe_port(host, p)), port_list))
    rows = [{'host': host, 'port': p, 'error': '', 'http_status': None, **r} for p, r in results]
    _send_alerts(rows)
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
                'fail_stages': [], 'hours': [], 'changes': [], 'steps': []}
        if last:
            item['steps'] = _steps(last)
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


def _steps(check):
    """Шаги сценария тестового пользователя последней проверки (REQ-ADM-006); [] — сценария не было."""
    if check.cabinet_ms is None and check.login_ms is None and check.stage not in STEP_LABELS:
        return []
    return [{'key': k, 'label': label, 'ms': getattr(check, f'{k}_ms'),
             'slow': (getattr(check, f'{k}_ms') or 0) > SLOW_STEP_MS}
            for k, label in STEP_LABELS.items() if k != 'login' or check.login_ms is not None]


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
