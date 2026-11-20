"""Логика технического бота (ops_bot, 2026-11-13): доступ, темы, тексты отчётов.
Хендлеры (ops_bot/handlers.py) только разбирают вход и отправляют то, что вернул сервис.

Доступ: пока OPS_BOT_OPEN=True — любой, кто написал боту (его сразу заносим в
подписчики); False — только OPS_BOT_WHITELIST и уже допущенные (`allowed`).
"""
from html import escape

from django.conf import settings
from django.utils import timezone

from blog.models import OPS_TOPICS
from data_base import data_controller as dc

TOPIC_LABELS = dict(OPS_TOPICS)
PERIODS = {'15m': 15, '1h': 60, '6h': 360, '24h': 1440, '7d': 10080}
PERIOD_LABELS = {'15m': '15 мин', '1h': '1 час', '6h': '6 часов', '24h': '24 часа', '7d': '7 дней'}
HISTORY_PAGE = 25


def h(text):
    return escape(str(text if text is not None else ''), quote=False)


def _whitelisted(telegram_id, username):
    allowed = getattr(settings, 'OPS_BOT_WHITELIST', set())
    return str(telegram_id) in allowed or (username or '').casefold() in allowed


def access(telegram_id, username='', full_name=''):
    """Подписчик из вайт-листа или None («доступа нет»). Вайт-лист — люди, добавленные
    по нику (/allow @ник; при первом сообщении к записи привязывается их id) и
    OPS_BOT_WHITELIST из .env."""
    telegram_id, username = str(telegram_id), (username or '').lstrip('@')
    subscriber = dc.get_ops_subscriber(telegram_id)
    if subscriber is None and username:
        pending = dc.ops_subscriber_by_username(username)
        if pending is not None and not pending.telegram_id:
            subscriber = dc.bind_ops_subscriber(pending, telegram_id, username, full_name or '')
    if subscriber is None:
        if not _whitelisted(telegram_id, username):
            return None
        subscriber, _ = dc.save_ops_subscriber(telegram_id, username=username, full_name=full_name or '', allowed=True)
        return subscriber
    dc.save_ops_subscriber(telegram_id, username=username or subscriber.username, full_name=full_name or '')
    if not subscriber.allowed and not _whitelisted(telegram_id, username):
        return None
    return subscriber


def allow(username, by):
    username = (username or '').strip().lstrip('@')
    if not username or ' ' in username:
        return 'Укажите ник: <code>/allow @username</code>'
    dc.allow_ops_username(username, by)
    return f'✅ @{h(username)} добавлен. Пусть напишет боту /start.'


def deny(username, me):
    username = (username or '').strip().lstrip('@')
    if not username:
        return 'Укажите ник: <code>/deny @username</code>'
    if username.casefold() == (me or '').casefold():
        return 'Себя убрать нельзя.'
    return f'⛔️ @{h(username)}: доступ снят.' if dc.deny_ops_username(username) else f'@{h(username)} нет в списке.'


def access_text():
    lines = ['<b>Доступ к техботу</b> (вайт-лист)']
    for s in dc.ops_subscribers_qs().filter(allowed=True).order_by('pk'):
        state = 'ещё не писал' if not s.telegram_id else f'id {s.telegram_id}'
        lines.append(f'• @{h(s.username or "?")} {h(s.full_name)} — {state}' + (f', добавил {h(s.added_by)}' if s.added_by else ''))
    lines += ['', 'Добавить: <code>/allow @username</code> · убрать: <code>/deny @username</code>']
    return '\n'.join(lines)


def toggle(subscriber, topic):
    if topic in TOPIC_LABELS:
        dc.set_ops_topic(subscriber, topic, not subscriber.wants(topic))
    return subscriber


def settings_text(subscriber):
    lines = ['<b>Что присылать</b> (нажмите, чтобы включить/выключить):']
    for topic, label in OPS_TOPICS:
        lines.append(f'{"✅" if subscriber.wants(topic) else "▫️"} {label}')
    return '\n'.join(lines)


def load_text(period):
    minutes = PERIODS.get(period, 60)
    s = dc.load_stats(minutes)
    ev = s['events']
    return '\n'.join([
        f'<b>Нагрузка за {PERIOD_LABELS.get(period, period)}</b>',
        '',
        f'🤖 Бот: апдейтов <b>{s["bot"]["n"]}</b>, уникальных людей <b>{s["bot"]["users"]}</b>, '
        f'ответов дольше 3 с: {s["slow_bot"]}',
        f'🌐 Сайт: запросов <b>{s["web"]["n"]}</b>, вошедших людей <b>{s["web"]["users"]}</b>, '
        f'гостей (по IP) {s["web"]["guests"]}, ответов дольше 3 с: {s["slow_web"]}',
        f'🆕 Регистраций: {ev.get("registration", 0)} · 🔑 входов: {ev.get("login", 0)} · '
        f'🔥 ошибок/медленных: {ev.get("error", 0)} · 🚀 деплоев: {ev.get("deploy", 0)}',
        f'≈ {s["bot"]["n"] / minutes:.1f} апдейтов бота и {s["web"]["n"] / minutes:.1f} запросов сайта в минуту',
    ])


USERS_PAGE = 15


def users_page(page=0):
    """Список людей по последнему действию: «имя в Telegram · @ник» → выбрать человека."""
    rows = dc.recent_users(USERS_PAGE, page * USERS_PAGE)
    total = dc.recent_users_count()
    items = []
    for user, last, tg_name in rows:
        name = tg_name or ' '.join(filter(None, [user.first_name, user.last_name])) or user.login or f'id {user.pk}'
        nick = f' · @{user.telegram_username.lstrip("@")}' if user.telegram_username else ''
        items.append((user.pk, f'{name}{nick}'[:60], timezone.localtime(last).strftime('%d.%m %H:%M')))
    head = f'<b>Пользователи</b> — по последнему действию, {page * USERS_PAGE + 1}–{page * USERS_PAGE + len(rows)} из {total}'
    return head, items, (page + 1) * USERS_PAGE < total


def system_text():
    """Сервер: CPU, память, диск, база, наши процессы."""
    import os
    import time as _time
    import psutil
    from django.conf import settings as conf
    names = {'runall': 'запуск (runall)', 'run_bot': 'основной бот', 'run_ops_bot': 'техбот',
             'runserver': 'сайт (runserver)', 'gunicorn': 'сайт (gunicorn)'}

    def label_of(args):
        for i, arg in enumerate(args):
            if arg.endswith('manage.py') and i + 1 < len(args) and args[i + 1] in names:
                return names[args[i + 1]]
        if any(arg == 'gunicorn' or arg.endswith('/gunicorn') for arg in args):
            return names['gunicorn']
        return None

    procs = []
    for proc in psutil.process_iter(['cmdline', 'memory_info']):
        label = label_of(proc.info.get('cmdline') or [])
        if label:
            try:
                proc.cpu_percent(None)
                procs.append((label, proc))
            except psutil.Error:
                pass
    total_cpu = psutil.cpu_percent(interval=0.7)
    grouped = {}
    for label, proc in procs:
        try:
            item = grouped.setdefault(label, [0, 0.0, 0])
            item[0] += 1
            item[1] += proc.cpu_percent(None)
            item[2] += proc.info['memory_info'].rss
        except psutil.Error:
            pass
    lines_proc = [f'• {h(label)}{f" ×{n}" if n > 1 else ""}: CPU {cpu:.0f}%, RAM {rss / 2**20:.0f} МБ'
                  for label, (n, cpu, rss) in grouped.items()]
    mem, swap = psutil.virtual_memory(), psutil.swap_memory()
    disk = psutil.disk_usage(str(conf.BASE_DIR))
    load = ' / '.join(f'{x:.2f}' for x in os.getloadavg()) if hasattr(os, 'getloadavg') else '—'
    db = conf.DATABASES['default']
    db_size = '—'
    if 'sqlite3' in db.get('ENGINE', ''):
        from pathlib import Path
        size = sum(p.stat().st_size for p in Path(db['NAME']).parent.glob(Path(db['NAME']).name + '*') if p.exists())
        db_size = f'{size / 2**20:.1f} МБ'
    uptime = int(_time.time() - psutil.boot_time())
    return '\n'.join([
        '<b>🖥 Сервер</b>',
        f'CPU: <b>{total_cpu:.0f}%</b> ({psutil.cpu_count()} ядр.), load avg 1/5/15 мин: {load}',
        f'RAM: <b>{mem.used / 2**20:.0f} / {mem.total / 2**20:.0f} МБ</b> ({mem.percent:.0f}%), '
        f'swap: {swap.used / 2**20:.0f} / {swap.total / 2**20:.0f} МБ',
        f'Диск: {disk.used / 2**30:.1f} / {disk.total / 2**30:.1f} ГБ ({disk.percent:.0f}%) · база: {db_size}',
        f'Аптайм сервера: {uptime // 86400} д {uptime % 86400 // 3600} ч',
        '', '<b>Процессы платформы</b>', *(lines_proc or ['не найдены']),
    ])


def user_card(user):
    from blog.services.ops_events import who
    joined = timezone.localtime(user.created_at).strftime('%d.%m.%Y %H:%M') if user.created_at else '—'
    last = timezone.localtime(user.last_login).strftime('%d.%m.%Y %H:%M') if user.last_login else '—'
    return '\n'.join([
        f'<b>{h(who(user))}</b>',
        f'Telegram id: <code>{h(user.telegram_id)}</code> · телефон: {h(user.phone or "—")} · логин: {h(user.login or "—")}',
        f'Зарегистрирован: {joined} · последний вход на сайт: {last}',
        f'Действий в боте: {len(dc.user_interactions(user, "bot"))} · на сайте: {len(dc.user_interactions(user, "web"))}',
        _ips_line(user),
    ])


def _ips_line(user):
    """IP человека на сайте: «адрес (запросов, последний раз)», свежие первыми."""
    rows = dc.user_web_ips(user, 5)
    if not rows:
        return 'IP на сайте: —'
    items = [f'<code>{h(r.ip)}</code> ({r.requests}, {timezone.localtime(r.last_seen_at):%d.%m %H:%M})' for r in rows]
    return 'IP на сайте: ' + ', '.join(items)


def _line(item, with_user=False):
    from blog.services.ops_events import who
    when = timezone.localtime(item.created_at).strftime('%d.%m %H:%M:%S')
    slow = f' <i>({item.duration_ms / 1000:.1f} с)</i>' if item.duration_ms and item.duration_ms >= 3000 else ''
    person = f'{h(who(item.user, item.username))} · ' if with_user else ''
    ip = (item.detail or {}).get('ip') if item.source == 'web' else ''
    ip = f' <i>· IP {h(ip)}</i>' if ip else ''
    return f'<code>{when}</code> {person}{h(item.action)}{slow}{ip}'


def history_page(user, source, page=0):
    """Страница истории (свежие сверху) и есть ли следующая."""
    items = dc.user_interactions(user, source)
    chunk = items[page * HISTORY_PAGE:(page + 1) * HISTORY_PAGE]
    title = 'боте' if source == 'bot' else 'на платформе'
    head = f'<b>История в {title}</b> — всего {len(items)}, стр. {page + 1}'
    body = [_line(item) for item in chunk] or ['пусто']
    return head + '\n' + '\n'.join(body), (page + 1) * HISTORY_PAGE < len(items)


def history_file(user, source):
    """Вся история одним текстовым файлом (для разбора)."""
    items = list(reversed(dc.user_interactions(user, source)))
    lines = []
    for item in items:
        when = timezone.localtime(item.created_at).strftime('%Y-%m-%d %H:%M:%S')
        extra = ''
        if source == 'web':
            d = item.detail or {}
            extra = f' | {d.get("status")} | {item.duration_ms} мс | IP {d.get("ip")} | {d.get("user_agent", "")[:80]}'
        elif item.duration_ms is not None:
            extra = f' | ответ {item.duration_ms} мс'
        lines.append(f'{when} | {item.action}{extra}')
    name = f'history_{source}_{user.pk}.txt'
    return name, ('\n'.join(lines) or 'пусто').encode('utf-8')


def activity_lines(items):
    """Поток действий: «время · человек · бот/сайт: действие»."""
    lines = []
    for item in items:
        where = '🤖' if item.source == 'bot' else '🌐'
        lines.append(f'{where} {_line(item, with_user=True)}')
    return lines


def status_text(health):
    s = dc.load_stats(60)
    pending = dc.ops_events_qs().filter(sent_at__isnull=True).count()
    return '\n'.join([
        '<b>Состояние</b>',
        f'Основной бот: {h(health.get("bot", "нет данных"))}',
        f'Проверено: {h(health.get("checked_at", "—"))}',
        f'Очередь событий техбота: {pending}',
        f'За час: бот {s["bot"]["n"]} апдейтов, сайт {s["web"]["n"]} запросов',
    ])


# --- оповещения пользователям: группировка (REQ-ADM-005) -----------------------------

NOTIFY_NAMES_LIMIT = 30


def _person(p):
    name = h(p.get('name') or p.get('chat_id') or '?')
    nick = (p.get('username') or '').lstrip('@')
    return f'{name} (<a href="https://t.me/{h(nick)}">@{h(nick)}</a>)' if nick else name


def _names(people, limit=NOTIFY_NAMES_LIMIT):
    shown = ', '.join(people[:limit])
    return shown + (f' и ещё {len(people) - limit}' if len(people) > limit else '')


def notification_groups(events, now, window_seconds):
    """События темы notifications → [(ids, текст)] по группам, чьё окно (`window_seconds` от
    первого события группы) закрылось к `now`. Отправки группы после окна — следующим сообщением."""
    from datetime import timedelta
    window = timedelta(seconds=window_seconds)
    groups = {}
    for e in events:
        key = (e.payload or {}).get('group') or f'single:{e.pk}'
        bucket = groups.setdefault(key, [])
        if not bucket or e.created_at - bucket[0].created_at <= window:
            bucket.append(e)
    result = []
    for bucket in groups.values():
        if now - bucket[0].created_at < window:
            continue
        p0 = bucket[0].payload or {}
        ok = [_person(e.payload or {}) for e in bucket if (e.payload or {}).get('ok', True)]
        failed = [f'{_person(e.payload or {})} — {h((e.payload or {}).get("error") or "ошибка")}'
                  for e in bucket if not (e.payload or {}).get('ok', True)]
        when = timezone.localtime(bucket[0].created_at).strftime('%d.%m %H:%M:%S')
        head = f'<code>{when}</code> {p0.get("icon", "🔔")} <b>{h(p0.get("label", "Оповещение"))}</b> — «{h(p0.get("short", ""))}»'
        lines = [head]
        if ok:
            lines.append(f'отправлено {len(ok)}: {_names(ok)}')
        if failed:
            lines.append(f'❌ не доставлено {len(failed)}: {_names(failed, 10)}')
        result.append(([e.pk for e in bucket], '\n'.join(lines)[:4000]))
    return result
