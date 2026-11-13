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


def access(telegram_id, username='', full_name=''):
    """Подписчик, если доступ есть (создаётся при первом сообщении), иначе None."""
    telegram_id = str(telegram_id)
    subscriber = dc.get_ops_subscriber(telegram_id)
    open_access = getattr(settings, 'OPS_BOT_OPEN', True)
    whitelisted = telegram_id in getattr(settings, 'OPS_BOT_WHITELIST', set())
    if subscriber is None:
        if not (open_access or whitelisted):
            return None
        subscriber, _ = dc.save_ops_subscriber(telegram_id, username=username or '', full_name=full_name or '', allowed=True)
        return subscriber
    dc.save_ops_subscriber(telegram_id, username=username or '', full_name=full_name or '')
    if not subscriber.allowed and not whitelisted:
        return None
    return subscriber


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


def user_card(user):
    from blog.services.ops_events import who
    joined = timezone.localtime(user.created_at).strftime('%d.%m.%Y %H:%M') if user.created_at else '—'
    last = timezone.localtime(user.last_login).strftime('%d.%m.%Y %H:%M') if user.last_login else '—'
    return '\n'.join([
        f'<b>{h(who(user))}</b>',
        f'Telegram id: <code>{h(user.telegram_id)}</code> · телефон: {h(user.phone or "—")} · логин: {h(user.login or "—")}',
        f'Зарегистрирован: {joined} · последний вход на сайт: {last}',
        f'Действий в боте: {len(dc.user_interactions(user, "bot"))} · на сайте: {len(dc.user_interactions(user, "web"))}',
    ])


def _line(item, with_user=False):
    from blog.services.ops_events import who
    when = timezone.localtime(item.created_at).strftime('%d.%m %H:%M:%S')
    slow = f' <i>({item.duration_ms / 1000:.1f} с)</i>' if item.duration_ms and item.duration_ms >= 3000 else ''
    person = f'{h(who(item.user, item.username))} · ' if with_user else ''
    return f'<code>{when}</code> {person}{h(item.action)}{slow}'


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
