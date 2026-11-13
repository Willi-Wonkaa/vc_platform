"""Логин и пароль, введённые при веб-регистрации, когда Telegram уже в базе (2026-11-13).

Второй аккаунт не создаём (register_view ведёт в бота), но то, что человек ввёл, не
теряем: сохраняем (пароль — хешем) под одноразовым токеном и даём ссылку
t.me/<бот>?start=weblogin_<токен>. Нажал «Старт» со своего Telegram (ник совпадает с
введённым) — логин и пароль ставятся на его профиль. С чужого Telegram — отказ, иначе
так можно было бы сменить пароль чужому аккаунту.
"""
import secrets
from datetime import timedelta

from django.contrib.auth.hashers import make_password

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger

logger = get_web_logger(__name__)

TTL = timedelta(days=1)
DEEP_LINK_PREFIX = 'weblogin_'


def remember(telegram_username, login, password) -> str:
    """Сохранить введённое и вернуть токен для deep-link бота."""
    token = secrets.token_urlsafe(16)
    dc.create_pending_credentials(token, dc.clean_telegram_username(telegram_username) or '',
                                  login, make_password(password))
    logger.info('Логин/пароль регистрации ждут подтверждения Telegram: login=%s', login)
    return token


def apply(token, telegram_id, telegram_username):
    """(профиль | None, ошибка | None). Ошибки: invalid — токена нет/использован/устарел;
    other_user — «Старт» нажали не с того Telegram; login_taken — логин успели занять;
    no_account — профиля этого Telegram нет."""
    pending = dc.get_pending_credentials(token, TTL)
    if pending is None:
        return None, 'invalid'
    username = dc.clean_telegram_username(telegram_username) or ''
    if not username or username.casefold() != pending.telegram_username.casefold():
        logger.warning('Логин/пароль регистрации: «Старт» с другого Telegram (@%s), токен не применён', username)
        return None, 'other_user'
    user = dc.get_user_by_telegram_id(str(telegram_id))
    if user is None:
        return None, 'no_account'
    if dc.is_login_taken(pending.login, exclude_user_id=user.pk):
        return None, 'login_taken'
    return dc.use_pending_credentials(pending, user), None


def pending_login(token):
    pending = dc.get_pending_credentials(token, TTL)
    return pending.login if pending else ''
