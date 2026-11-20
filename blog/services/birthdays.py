"""Дни рождения в боте (решение пользователя 2026-11-14).

- Поздравление: всем пользователям с Telegram в день рождения, не раньше
  `birthday_greeting_hour` (Const, 10:00 по Москве).
- Подсказка команде: смена в ближайшие `birthday_team_days` (Const, 3) дня, у человека
  на ней день рождения в день смены или за 1–3 дня до неё → тим-лидерам позиции, чтобы
  поздравили на смене. Один раз в год на человека.
29 февраля в невисокосный год считается 28 февраля. Вызывается раз в минуту циклом
бота (tg_bot/notifier.py → _process_shift_reminders); повторов нет — BirthdayNotice.
"""
import calendar
import datetime
from html import escape

from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger
from blog.services.notifications import notify_user

logger = get_web_logger(__name__)


def birthday_in(birthday, year):
    if birthday.month == 2 and birthday.day == 29 and not calendar.isleap(year):
        return datetime.date(year, 2, 28)
    return birthday.replace(year=year)


def _name(user):
    return ' '.join(p for p in (user.last_name, user.first_name) if p) or f'#{user.pk}'


def enqueue_due_birthdays():
    """Поставить в очередь поздравления и подсказки командам. Возвращает число сообщений."""
    now = timezone.localtime(timezone.now())
    if now.hour < int(dc.get_const('birthday_greeting_hour', default=10)):
        return 0
    return _greetings(now.date()) + _team_heads_up(now.date())


def _greeting_candidates(today):
    """Кому сегодня положено поздравление (ещё не поздравлен в этом году)."""
    candidates = dc.users_qs().filter(birthday__month=today.month).exclude(telegram_id__isnull=True).exclude(telegram_id='')
    return [user for user in candidates
            if birthday_in(user.birthday, today.year) == today
            and not dc.birthday_notice_exists(user, today.year, 'greeting')]


def _greeting_text(user):
    from tg_bot.templates_loader import render
    return render('notify/birthday_greeting', name=escape(user.first_name or _name(user)))


def _greetings(today):
    sent = 0
    for user in _greeting_candidates(today):
        notify_user(user, _greeting_text(user), kind='birthday_greeting')
        dc.create_birthday_notice(user, today.year, 'greeting')
        sent += 1
    if sent:
        logger.info('Поздравления с днём рождения поставлены в очередь: %s', sent)
    return sent


def _team_candidates(today):
    """[(user, год ДР, тим-лидеры, текст)] — о чьём ДР на смене сегодня сказать команде."""
    from tg_bot.templates_loader import render
    from blog.services.formatting import fmt_time
    from blog.services.position_pool import position_full_title
    days = int(dc.get_const('birthday_team_days', default=3))
    result, seen = [], set()
    shifts = (dc.event_shifts_qs().filter(day__gte=today, day__lte=today + datetime.timedelta(days=days))
              .exclude(event__event_status='finished').select_related('event__event_group').order_by('day', 'start_time'))
    for shift in shifts:
        leads = [s.user for s in dc.event_staff_qs().filter(event=shift.event, staff_role='team_lead').select_related('user')]
        if not leads:
            continue
        for part in dc.participations_qs().filter(event_day=shift, user__birthday__isnull=False).select_related('user'):
            user = part.user
            bday = birthday_in(user.birthday, shift.day.year)
            if not (shift.day - datetime.timedelta(days=days) <= bday <= shift.day):
                continue
            if (user.pk, bday.year) in seen or dc.birthday_notice_exists(user, bday.year, 'team'):
                continue
            seen.add((user.pk, bday.year))
            gap = (shift.day - bday).days
            when = 'в день смены' if gap == 0 else f'за {gap} дн. до смены'
            text = render('notify/birthday_team', name=escape(_name(user)), date=f'{bday:%d.%m}', when=when,
                          shift=f'{shift.day:%d.%m} {fmt_time(shift.start_time)}',
                          position=escape(position_full_title(shift.event)))
            result.append((user, bday.year, leads, text))
    return result


def _team_heads_up(today):
    sent = 0
    for user, year, leads, text in _team_candidates(today):
        for lead in leads:
            notify_user(lead, text, kind='birthday_team')
        dc.create_birthday_notice(user, year, 'team')
        sent += len(leads)
    return sent


def planned(now, until) -> list:
    """Прогноз (REQ-ADM-004): поздравления и подсказки командам до `until` — тем же отбором,
    что `enqueue_due_birthdays`, без отправки и записи. Время — `birthday_greeting_hour` дня
    (сегодня после этого часа — ближайшая минута). → [{key, user, kind, text, when, send}];
    у подсказки команде по строке на тим-лидера с общим ключом."""
    from blog.services.notifications import _has_telegram_chat
    hour = int(dc.get_const('birthday_greeting_hour', default=10))
    tz = timezone.get_current_timezone()
    local_now = timezone.localtime(now)
    result, keys = [], set()
    day = local_now.date()
    while True:
        when = timezone.make_aware(datetime.datetime.combine(day, datetime.time(hour)), tz)
        if when > until:
            break
        when = max(when, now)
        for user in _greeting_candidates(day):
            key = f'birthday_greeting:{user.pk}:{day.year}'
            if key in keys or not _has_telegram_chat(user):
                continue
            keys.add(key)
            result.append({'key': key, 'user': user, 'kind': 'birthday_greeting', 'text': _greeting_text(user),
                           'when': when, 'source': SOURCE, 'send': _greeting_sender(user, day.year)})
        for user, year, leads, text in _team_candidates(day):
            key = f'birthday_team:{user.pk}:{year}'
            if key in keys:
                continue
            keys.add(key)
            send = _team_sender(user, year, leads, text)
            for lead in leads:
                if _has_telegram_chat(lead):
                    result.append({'key': key, 'user': lead, 'kind': 'birthday_team', 'text': text,
                                   'when': when, 'source': SOURCE, 'send': send})
        day += datetime.timedelta(days=1)
    return result


SOURCE = 'Дни рождения (blog/services/birthdays.py)'


def _greeting_sender(user, year):
    def send(by=None):
        dc.create_birthday_notice(user, year, 'greeting')
        return notify_user(user, _greeting_text(user), kind='birthday_greeting')
    return send


def _team_sender(user, year, leads, text):
    def send(by=None):
        dc.create_birthday_notice(user, year, 'team')
        for lead in leads:
            notify_user(lead, text, kind='birthday_team')
    return send
