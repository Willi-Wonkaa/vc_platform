"""REQ-ADM-006: доставка красных оповещений хелсчека в технический бот.

Проверки идут на тестовом стенде, а техбот и его подписчики — на проде. Поэтому:
1. стенд отдаёт событие на прод: POST `https://<прод>[:порт]/tech/health-ingest/` с общим секретом
   `HEALTH_INGEST_SECRET` (перебирает https-порты из `PORT_HEALTH_PORTS` — какой-то может быть жив);
   прод пишет `OpsEvent(kind='health')`, техбот рассылает подписчикам темы «Хелсчеки»;
2. прод не принял ни на одном порту (лежит) — стенд шлёт сам: Bot API `sendMessage` через
   `TG_API_URL` токеном техбота `OPS_BOT_TOKEN` в чаты `HEALTH_ALERT_CHAT_IDS`. Только sendMessage —
   без getUpdates, бот на стенде не запускается и polling прода не задевает.
"""
import hmac
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

logger = logging.getLogger('vc.web.ops')

INGEST_PATH = '/tech/health-ingest/'
TIMEOUT = 5
MAX_TEXT = 2000


def _post_json(url, body, headers, timeout=TIMEOUT):
    """POST JSON → (status, разобранный JSON-ответ или {})."""
    request = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST',
                                     headers={'Content-Type': 'application/json', 'User-Agent': 'vc-port-health/2',
                                              **headers})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 — URL из настроек
            raw = response.read(65536)
            status = response.status
    except urllib.error.HTTPError as error:
        return error.code, {}
    try:
        return status, json.loads(raw or b'{}')
    except ValueError:
        return status, {}


def _ingest_urls():
    from blog.services import port_health
    host = port_health.target()
    if not host:
        return []
    return [f'https://{host}{"" if p == 443 else f":{p}"}{INGEST_PATH}'
            for p in port_health.ports() if p not in port_health.HTTP_PORTS]


def _to_prod(text, payload):
    secret = getattr(settings, 'HEALTH_INGEST_SECRET', '')
    if not secret:
        return False
    for url in _ingest_urls():
        try:
            status, data = _post_json(url, {'text': text, 'payload': payload or {}}, {'X-Health-Secret': secret})
            if status == 200 and data.get('ok'):
                return True
            logger.warning('health: прод не принял оповещение %s: HTTP %s', url, status)
        except Exception as error:  # noqa: BLE001 — сеть: пробуем следующий порт
            logger.warning('health: прод недоступен %s: %s', url, error)
    return False


def _to_telegram(text):
    token = getattr(settings, 'OPS_BOT_TOKEN', '')
    chats = getattr(settings, 'HEALTH_ALERT_CHAT_IDS', []) or []
    if not token or not chats:
        return False
    base = (getattr(settings, 'TG_API_URL', '') or 'https://api.telegram.org').rstrip('/')
    sent = False
    for chat in chats:
        try:
            status, data = _post_json(f'{base}/bot{token}/sendMessage',
                                      {'chat_id': chat, 'text': text, 'disable_web_page_preview': True}, {})
            sent = sent or (status == 200 and bool(data.get('ok')))
            if status != 200:
                logger.warning('health: Telegram не принял сообщение для %s: HTTP %s', chat, status)
        except Exception as error:  # noqa: BLE001
            logger.warning('health: Telegram недоступен (%s): %s', chat, error)
    return sent


def deliver(text, payload=None):
    """Отправить оповещение: сначала через прод, иначе напрямую в Telegram. True — доставлено."""
    text = text[:MAX_TEXT]
    if _to_prod(text, payload):
        return True
    return _to_telegram(text)


# --- прод: приём ------------------------------------------------------------------------

def ingest_allowed(secret):
    expected = getattr(settings, 'HEALTH_INGEST_SECRET', '')
    return bool(expected) and hmac.compare_digest(str(secret or ''), expected)


def ingest(data):
    """Записать принятое оповещение в очередь техбота (тема «health»)."""
    from blog.services import ops_events
    text = str((data or {}).get('text') or '').strip()[:MAX_TEXT]
    if not text:
        return False
    payload = data.get('payload') if isinstance(data.get('payload'), dict) else {}
    ops_events.emit('health', text, {**payload, 'source': 'stand'})
    return True
