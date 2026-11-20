"""Стоп-лист «не работаем с …» (REQ-ROLE-005).

Отдельно от чёрного списка (`User.status == 'blacklisted'` — «больше не берём на смены»):
сюда попадают люди, с которыми центр не работает ни при каких обстоятельствах. Им бот
отвечает стандартной отбивкой (`tg_bot/templates_text/common/hard_banned.txt`) и ничего
больше не делает, на сайт они не входят, уведомления им не уходят.

Матчинг:
- ник — без «@» и регистра;
- `telegram_id` запоминается при первой встрече (бот, Telegram-вход) — смена ника бан не снимает;
- по нику совпадение засчитывается, только пока у записи нет `telegram_id` или он тот же
  (иначе ник занял другой человек после смены ника забаненным).

Доступ к данным — через `data_controller`; ACL (менеджер/техадмин) — в вьюхах через
`manager_required`.
"""
import re
from datetime import timedelta

from django.utils import timezone

from data_base import data_controller as dc

REPLY_INTERVAL_CONST = 'hard_ban_reply_interval_minutes'
REPLY_INTERVAL_DEFAULT = 60
_USERNAME_RE = re.compile(r'^[a-z0-9_]{3,64}$')


def normalize_username(value) -> str:
    """«@Ivan_Petrov», «t.me/ivan_petrov» → «ivan_petrov»."""
    return dc.clean_telegram_username(value or '').lower()


def parse_usernames(text):
    """Строка с никами через пробел/запятую/точку с запятой/новую строку → (валидные, невалидные), без дублей."""
    valid, invalid = [], []
    for raw in re.split(r'[\s,;]+', text or ''):
        if not raw.strip():
            continue
        name = normalize_username(raw)
        bucket = valid if _USERNAME_RE.match(name) else invalid
        item = name if bucket is valid else raw.strip()
        if item not in bucket:
            bucket.append(item)
    return valid, invalid


def _real_tg_id(value) -> str:
    """Настоящий числовой telegram_id (служебные `web_register:…`/`import:…` не годятся)."""
    value = str(value or '')
    return value if value.lstrip('-').isdigit() else ''


def add_usernames(text, note='', added_by=None) -> dict:
    """Добавляет ники в стоп-лист. Если пользователь с таким ником уже есть — сразу связывает
    запись с ним и запоминает его telegram_id. Возвращает {'added', 'existing', 'invalid'}."""
    valid, invalid = parse_usernames(text)
    existing = dc.hard_ban_usernames(valid)
    added = []
    for name in valid:
        if name in existing:
            continue
        users = dc.users_by_telegram_username(name)
        user = users[0] if users else None
        dc.create_hard_ban(name, note=(note or '').strip(), added_by=added_by, user=user,
                           telegram_id=_real_tg_id(user.telegram_id) if user else '')
        added.append(name)
    return {'added': added, 'existing': [n for n in valid if n in existing], 'invalid': invalid}


def remove(ban_id, by=None):
    ban = dc.get_hard_ban(ban_id)
    if ban is None:
        return None
    dc.delete_hard_ban(ban, by=by)
    return ban


def entries():
    return dc.hard_bans_qs().order_by('-created_at')


def _username_matches(ban, telegram_id) -> bool:
    return not ban.telegram_id or not telegram_id or ban.telegram_id == str(telegram_id)


def find_for_telegram(telegram_id, username=None, remember=True):
    """Запись стоп-листа для Telegram-отправителя или None. При совпадении по нику — запоминает
    telegram_id (и связывает с пользователем, если он уже есть на платформе)."""
    telegram_id = _real_tg_id(telegram_id)
    name = normalize_username(username)
    for ban in dc.find_hard_bans(telegram_id=telegram_id, username=name):
        if telegram_id and ban.telegram_id == telegram_id:
            return ban
        if name and ban.telegram_username == name and _username_matches(ban, telegram_id):
            if remember and telegram_id and not ban.telegram_id:
                ban.telegram_id = telegram_id
                fields = ['telegram_id']
                if ban.user_id is None:
                    user = dc.get_user_by_telegram_id(telegram_id)
                    if user is not None:
                        ban.user = user
                        fields.append('user')
                dc.update_hard_ban(ban, fields)
            return ban
    return None


def is_user_banned(user) -> bool:
    """Пользователь платформы в стоп-листе: связан с записью, его telegram_id или ник в списке."""
    if user is None or not getattr(user, 'pk', None):
        return False
    telegram_id = _real_tg_id(user.telegram_id)
    name = normalize_username(user.telegram_username)
    for ban in dc.find_hard_bans(telegram_id=telegram_id, username=name, user=user):
        if ban.user_id == user.pk or (telegram_id and ban.telegram_id == telegram_id):
            return True
        if name and ban.telegram_username == name and _username_matches(ban, telegram_id):
            return True
    return False


def is_username_banned(username) -> bool:
    """Ник в стоп-листе (веб-регистрация с этим ником не принимается)."""
    name = normalize_username(username)
    return bool(name) and bool(dc.hard_ban_usernames([name]))


def reply_interval_minutes() -> float:
    return float(dc.get_const(REPLY_INTERVAL_CONST, default=REPLY_INTERVAL_DEFAULT))


def bot_gate(telegram_id, username=None):
    """Проверка апдейта бота. None — человек не в стоп-листе, апдейт обрабатывается как обычно.
    Иначе {'reply': bool} — апдейт не обрабатывать; reply=True — пора ответить отбивкой
    (не чаще раза в `hard_ban_reply_interval_minutes`)."""
    ban = find_for_telegram(telegram_id, username)
    if ban is None:
        return None
    now = timezone.now()
    if ban.last_replied_at and now - ban.last_replied_at < timedelta(minutes=reply_interval_minutes()):
        return {'reply': False}
    ban.last_replied_at = now
    dc.update_hard_ban(ban, ['last_replied_at'])
    return {'reply': True}


def banned_telegram_ids() -> set:
    return dc.hard_banned_telegram_ids()


def reply_text() -> str:
    """Стандартная отбивка — текст пользователь правит в `common/hard_banned.txt`."""
    from tg_bot.templates_loader import render
    return render('common/hard_banned')
