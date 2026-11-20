"""События для технического бота (ops_bot, 2026-11-13).

Сайт и основной бот только записывают событие (одна вставка в `ops_events` /
`interaction_log`); рассылает отдельный процесс `manage.py run_ops_bot`. Любой сбой
телеметрии глотается — пользователь из-за неё ошибку не увидит.

Темы (каждую подписчик включает отдельно): deploy, registration, login, error
(критические ошибки, медленный сайт > 3 с, медленный/молчащий бот), activity
(поток действий — читается прямо из `interaction_log`), notifications (оповещения,
отправленные пользователям, REQ-ADM-005 — группируются в ops_bot/sender.py), health (красные
хелсчеки со стенда, REQ-ADM-006). Служебный пользователь мониторинга и гостевые запросы самого
монитора (`is_monitoring`) в поток действий, «вход» и «новый IP» не попадают.
"""
import logging
import time
from html import escape

from django.conf import settings
from django.utils import timezone

from data_base import data_controller as dc

logger = logging.getLogger('vc.web.ops')

SLOW_MS = 3000
# Поля форм, значения которых не пишем никогда (только имя поля).
SENSITIVE = ('password', 'passwd', 'secret', 'token', 'csrf', 'code', 'captcha')
SKIP_PATHS = ('/static/', '/media/', '/healthz/', '/favicon', '/analytics/ping/', '/analytics/leave/',
              '/analytics/click/', '/analytics/perf/', '/robots.txt', '/tech/health-ingest/')
MONITOR_UA_PREFIX = 'vc-port-health/'  # User-Agent проверок со стенда (REQ-ADM-003/006)


def is_monitoring(request):
    """REQ-ADM-006: запрос служебного пользователя мониторинга или гостевой запрос самого монитора."""
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated:
        return bool(getattr(user, 'is_service', False))
    return request.META.get('HTTP_USER_AGENT', '').startswith(MONITOR_UA_PREFIX)


def emit(kind, text, payload=None):
    try:
        dc.create_ops_event(kind, text, payload)
    except Exception:  # телеметрия не должна ронять запрос
        logger.exception('ops: не удалось записать событие %s', kind)


def who(user, username=''):
    """«Иван Петров (@ivan, id 12)» — как человек виден в сообщениях бота."""
    if user is None:
        return f'@{username}' if username else 'гость'
    nick = user.telegram_username or username
    name = ' '.join(filter(None, [user.first_name, user.last_name])) or user.login or f'id {user.pk}'
    return f'{name} ({"@" + nick.lstrip("@") + ", " if nick else ""}id {user.pk})'


# --- запрос сайта -------------------------------------------------------------------

def client_ip(request):
    # За Cloudflare настоящий IP посетителя — в CF-Connecting-IP (X-Forwarded-For
    # начинается с него же, но надёжнее брать заголовок Cloudflare).
    cloudflare = request.META.get('HTTP_CF_CONNECTING_IP', '').strip()
    if cloudflare:
        return cloudflare
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return (forwarded.split(',')[0].strip() if forwarded else '') or request.META.get('HTTP_X_REAL_IP') \
        or request.META.get('REMOTE_ADDR', '')


def request_info(request, response=None, duration_ms=None):
    """Всё, что известно о запросе и человеке, — для разбора медленных ответов и ошибок."""
    user = getattr(request, 'user', None)
    user = user if user is not None and user.is_authenticated else None
    meta = request.META
    session = getattr(request, 'session', None)
    info = {
        'time': timezone.localtime().isoformat(timespec='seconds'),
        'method': request.method, 'path': request.path, 'query': meta.get('QUERY_STRING', '')[:500],
        'view': getattr(getattr(request, 'resolver_match', None), 'view_name', '') or '',
        'status': getattr(response, 'status_code', None), 'duration_ms': duration_ms,
        'ip': client_ip(request), 'forwarded_for': meta.get('HTTP_X_FORWARDED_FOR', ''),
        'user_agent': meta.get('HTTP_USER_AGENT', '')[:400], 'referer': meta.get('HTTP_REFERER', '')[:400],
        'accept_language': meta.get('HTTP_ACCEPT_LANGUAGE', '')[:100],
        'ajax': request.headers.get('X-Requested-With') == 'XMLHttpRequest',
        'content_length': meta.get('CONTENT_LENGTH', ''), 'host': meta.get('HTTP_HOST', ''),
        'scheme': request.scheme, 'session': (session.session_key or '')[:12] if session is not None else '',
        'user_id': user.pk if user else None,
        'user': who(user) if user else 'гость',
        'webapp': bool(session is not None and session.get('is_webapp_session')),
        'response_bytes': len(getattr(response, 'content', b'') or b'') if response is not None and not getattr(response, 'streaming', False) else None,
    }
    if session is not None and session.get('impersonator_id'):
        info['impersonated_by'] = session['impersonator_id']  # REQ-ADM-002
    if request.method == 'POST':
        info['form_fields'] = sorted(k for k in request.POST.keys() if not k.startswith('csrf'))[:40]
        info['form_action'] = request.POST.get('action', '')[:100]
    return info


def _web_action(info):
    if info['method'] == 'GET':
        return f'открыл {info["path"]}' + (f'?{info["query"][:120]}' if info['query'] else '')
    action = f' action={info["form_action"]}' if info.get('form_action') else ''
    return f'{info["method"]} {info["path"]}{action}'


def _track_ip(info, user):
    """IP веб-клиента → web_client_ips; новая пара «IP + человек» → техбот (тема «ip»)."""
    if not info['ip']:
        return
    row, created = dc.touch_web_ip(info['ip'], user, user_agent=info['user_agent'], path=info['path'])
    if created:
        browser = f' · {info["user_agent"][:80]}' if info['user_agent'] else ''
        emit('ip', f'🌐 Новый IP {info["ip"]} — {info["user"]}{browser} · {info["method"]} {info["path"]}',
             {'type': 'new_ip', **info})


def track_web_request(request, response, duration_ms):
    """Вызывается middleware после каждого ответа сайта."""
    try:
        if request.path.startswith(SKIP_PATHS) or is_monitoring(request):
            return
        user = getattr(request, 'user', None)
        user = user if user is not None and user.is_authenticated else None
        # Сканеры (/.env, /wp-login.php…): гость + 404 — не пишем ни в поток, ни в «новые IP».
        if user is None and getattr(response, 'status_code', 200) == 404:
            return
        info = request_info(request, response, duration_ms)
        dc.create_interaction('web', user=user, telegram_id=getattr(user, 'telegram_id', '') or '',
                              username=getattr(user, 'telegram_username', '') or '', action=_web_action(info),
                              detail=info, duration_ms=duration_ms)
        _track_ip(info, user)
        if duration_ms >= SLOW_MS:
            emit('error', f'🐢 Сайт ответил за {duration_ms / 1000:.1f} с: {info["method"]} {info["path"]} '
                          f'(статус {info["status"]}) — {info["user"]}, IP {info["ip"]}', {'type': 'slow_web', **info})
    except Exception:
        logger.exception('ops: сбой учёта запроса')


def client_slow_load(request, duration_ms, page, details):
    """Браузер сообщил: страница грузилась дольше 3 с (сеть + рендер, а не только сервер)."""
    info = request_info(request)
    info.update({'type': 'slow_client', 'page': page[:300], 'load_ms': duration_ms, 'timing': details})
    emit('error', f'🐢 Страница у пользователя грузилась {duration_ms / 1000:.1f} с: {page[:120]} — '
                  f'{info["user"]}, IP {info["ip"]}', info)


def server_error(request, exc_text):
    info = request_info(request)
    info['type'] = 'web_500'
    emit('error', f'🔥 Ошибка 500: {info["method"]} {info["path"]} — {info["user"]}\n{exc_text[-1500:]}', info)


# --- регистрация / вход -------------------------------------------------------------

def registration(user, source, request=None):
    payload = {'user_id': user.pk, 'source': source}
    if request is not None:
        payload.update(request_info(request))
    where = {'web': 'на сайте', 'bot': 'в боте'}.get(source, source)
    emit('registration', f'🆕 Регистрация {where}: {who(user)}', payload)


def login(user, request=None, method=''):
    if getattr(user, 'is_service', False):  # REQ-ADM-006: вход монитора — не событие
        return
    payload = {'user_id': user.pk, 'method': method}
    if request is not None:
        payload.update(request_info(request))
    ip = f', IP {payload.get("ip")}' if payload.get('ip') else ''
    emit('login', f'🔑 Вход на сайт{f" ({method})" if method else ""}: {who(user)}{ip}', payload)


def impersonation(kind, admin, target, request=None):
    """Начало/конец входа техадмина под пользователем (REQ-ADM-002) → техбот."""
    payload = {'type': f'impersonation_{kind}', 'admin_id': admin.pk, 'user_id': target.pk}
    if request is not None:
        payload.update(request_info(request))
    text = ('🕵️ Вход под пользователем: {a} → {t}' if kind == 'start'
            else '🕵️ Возврат в свой аккаунт: {a} ← {t}').format(a=who(admin), t=who(target))
    emit('login', text, payload)


# --- основной бот -------------------------------------------------------------------

def track_bot_update(*, user, telegram_id, username, kind, text, button='', duration_ms=None, chat_id=None, tg_name=''):
    try:
        if kind == 'callback':
            action = f'нажал «{button or text}»' + (f' [{text}]' if button else '')
        else:
            action = f'написал «{text}»'
        dc.create_interaction('bot', user=user, telegram_id=telegram_id, username=username or '', action=action,
                              detail={'kind': kind, 'data': text[:300], 'button': button[:200], 'chat_id': chat_id, 'tg_name': tg_name[:200]},
                              duration_ms=duration_ms)
        if duration_ms is not None and duration_ms >= SLOW_MS:
            emit('error', f'🐢 Бот ответил за {duration_ms / 1000:.1f} с: {action} — {who(user, username)}',
                 {'type': 'slow_bot', 'telegram_id': str(telegram_id), 'action': action, 'duration_ms': duration_ms})
    except Exception:
        logger.exception('ops: сбой учёта апдейта бота')


# --- оповещения пользователям (REQ-ADM-005) -----------------------------------------

NOTIFY_ICONS = {
    'shift_reminder': '⏰', 'feedback_request': '⭐', 'birthday_greeting': '🎂', 'birthday_team': '🎂',
    'broadcast': '📣', 'manual': '✍️', 'other': '🔔',
}
NOTIFY_WINDOW_SECONDS = 60  # отправки одной группы в этом окне — одним сообщением техбота


def user_notification(chat_id, text, kind, ok=True, error=''):
    """Бот отправил (или не смог отправить) оповещение пользователю → событие темы
    notifications. Группа — тип + текст: одно напоминание всем участникам смены, одна
    рассылка. Любой сбой глотается — отправке пользователю не мешает."""
    try:
        import hashlib
        from blog.services.notification_queue import KIND_LABELS, shorten
        user = dc.users_qs().filter(telegram_id=str(chat_id)).first()
        name = (' '.join(filter(None, [user.last_name, user.first_name])) or user.full_name) if user else f'чат {chat_id}'
        kind = kind or 'other'
        digest = hashlib.sha1((text or '').encode('utf-8')).hexdigest()[:12]
        payload = {
            'type': 'user_notification', 'group': f'{kind}:{digest}', 'kind': kind,
            'label': KIND_LABELS.get(kind, kind), 'icon': NOTIFY_ICONS.get(kind, '🔔'),
            'short': shorten(text), 'chat_id': str(chat_id), 'user_id': user.pk if user else None,
            'name': name, 'username': (user.telegram_username or '').lstrip('@') if user else '',
            'ok': bool(ok), 'error': str(error)[:300],
        }
        status = 'отправлено' if ok else f'не доставлено ({payload["error"]})'
        emit('notifications', f'{payload["icon"]} {payload["label"]} — {name}: {status}', payload)
    except Exception:
        logger.exception('ops: не удалось записать оповещение пользователю')


def deploy(status, commit='', message=''):
    icon = '✅' if status == 'ok' else '❌'
    text = f'{icon} Деплой {"успешен" if status == "ok" else "не удался"}: {commit}'
    if message:
        text += f'\n{message}'
    emit('deploy', text, {'status': status, 'commit': commit, 'message': message})


def html(text):
    return escape(str(text), quote=False)


def enabled():
    return bool(getattr(settings, 'OPS_BOT_TOKEN', ''))
