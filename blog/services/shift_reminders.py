"""Напоминания волонтёрам о сменах в Telegram (через очередь bot_outbox).

Кому: всем с одобренным решением по смене (ApplicationShiftDecision.approved) и
реальным Telegram-чатом. Когда (время — из таблицы Const, ниже значения по умолчанию):
  evening — накануне в 20:00 по Москве: «завтра смена»;
  morning — за 3 часа до начала;
  qr      — за 30 минут: «покажи QR в штабе — /get_qr».
Каждое уходит один раз (таблица shift_reminders). Если человека одобрили поздно и
наступило сразу несколько напоминаний, отправляется только самое свежее, остальные
помечаются пропущенными — без пачки устаревших сообщений.

Вызывается диспетчером уведомлений бота (tg_bot/notifier.py) раз в минуту.
"""
from datetime import datetime, time, timedelta

from django.db import close_old_connections
from django.utils import timezone

from data_base import data_controller as dc
from blog.services.notifications import _has_telegram_chat, notify_user
from tg_bot.templates_loader import render

KINDS = ('evening', 'morning', 'qr')  # по возрастанию времени отправки


def _settings():
    return {
        'evening_hour': dc.get_const('reminder_evening_hour', 20.0),
        'morning_hours': dc.get_const('reminder_morning_hours_before', 3.0),
        'qr_minutes': dc.get_const('reminder_qr_minutes_before', 30.0),
    }


def due_times(start_time, cfg) -> dict:
    """Момент отправки каждого напоминания для смены, начинающейся в start_time."""
    local_start = timezone.localtime(start_time)
    hour = int(cfg['evening_hour'])
    minute = int(round((cfg['evening_hour'] - hour) * 60))
    evening = timezone.make_aware(
        datetime.combine(local_start.date() - timedelta(days=1), time(hour, minute)),
        timezone.get_current_timezone(),
    )
    return {
        'evening': evening,
        'morning': start_time - timedelta(hours=cfg['morning_hours']),
        'qr': start_time - timedelta(minutes=cfg['qr_minutes']),
    }


def _place(shift) -> str:
    """Место смены ссылкой на карту (2026-11-13): своя ссылка локации или поиск в
    Яндекс.Картах по названию; у смены нет локации — локация позиции."""
    from html import escape
    from urllib.parse import quote
    location = shift.location or shift.event.location
    if location is None:
        return render('notify/reminder_place_unknown')
    url = location.map_link or f'https://yandex.ru/maps/?text={quote(location.name)}'
    return render('notify/reminder_place', url=escape(url, quote=True), place=escape(location.name))


def _time(shift) -> str:
    start, end = timezone.localtime(shift.start_time), timezone.localtime(shift.end_time)
    return f'{start:%H:%M}–{end:%H:%M}' if end > start else f'начало в {start:%H:%M}'


def reminder_text(kind: str, shift, cfg) -> str:
    """Тексты — tg_bot/templates_text/notify/reminder_*.txt. В каждом — время смены и
    место со ссылкой, чтобы никто не перепутал точку."""
    event = shift.event
    common = {'title': event.title, 'time': _time(shift), 'place': _place(shift)}
    if kind == 'evening':
        return render('notify/reminder_evening', date=shift.day.strftime('%d.%m'), **common)
    if kind == 'morning':
        return render('notify/reminder_morning', hours=_settings_hours(cfg['morning_hours']), **common)
    return render('notify/reminder_qr', minutes=int(cfg['qr_minutes']), **common)


def _settings_hours(value: float) -> str:
    n = int(value) if float(value).is_integer() else value
    if isinstance(n, int):
        if n % 10 == 1 and n % 100 != 11:
            return f'{n} час'
        if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
            return f'{n} часа'
        return f'{n} часов'
    return f'{n} ч'


def enqueue_due_shift_reminders(now=None) -> int:
    """Ставит в очередь наступившие напоминания. Возвращает число отправленных."""
    close_old_connections()  # бот — долгоживущий процесс, соединение могло протухнуть
    now = now or timezone.now()
    cfg = _settings()
    # Самое раннее напоминание — накануне вечером, т.е. не дальше ~2 суток до старта.
    decisions = dc.approved_shift_decisions_starting_between(now, now + timedelta(days=2))
    sent = 0
    seen = set()
    for decision in decisions:
        user, shift = decision.application.user, decision.shift
        if (user.id, shift.id) in seen or not _has_telegram_chat(user):
            continue
        seen.add((user.id, shift.id))
        times = due_times(shift.start_time, cfg)
        due = [kind for kind in KINDS if times[kind] <= now]
        if not due:
            continue
        done = dc.shift_reminder_kinds(user, shift)
        if due[-1] in done:
            continue
        for kind in due[:-1]:
            if kind not in done:
                dc.create_shift_reminder(user, shift, kind, sent=False)
        dc.create_shift_reminder(user, shift, due[-1], sent=True)
        notify_user(user, reminder_text(due[-1], shift, cfg))
        sent += 1
    return sent
