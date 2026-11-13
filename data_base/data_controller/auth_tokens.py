"""Доступ к данным: одноразовые токены Telegram-входа/верификации и веб-сессии.

`TelegramAuthToken` (вход по ссылке из бота) и `TelegramVerifyToken` (подтверждение
«это мой аккаунт») — инфраструктура аутентификации; сюда же инвалидация Django-`Session`
(разлогин при смене кредов/отклонении верификации). Единый слой доступа — чтобы
сервисы аутентификации не ходили в ORM напрямую.
"""
from typing import Optional

from django.contrib.sessions.models import Session
from django.utils import timezone

from blog.models import PendingWebCredentials, TelegramAuthToken, TelegramVerifyToken, User


# --- TelegramAuthToken (вход по ссылке из бота) ---
def invalidate_user_auth_tokens(user: User) -> None:
    """Гасит одноразовые ссылки входа (многоразовые ссылки сканера живут своё время)."""
    TelegramAuthToken.objects.filter(user=user, used_at__isnull=True, reusable=False).update(used_at=timezone.now())


def create_auth_token(user: User, expires_at, reusable: bool = False) -> TelegramAuthToken:
    return TelegramAuthToken.objects.create(user=user, expires_at=expires_at, reusable=reusable)


def get_auth_token(token: str) -> Optional[TelegramAuthToken]:
    return TelegramAuthToken.objects.filter(token=token).select_related('user').first()


# --- TelegramVerifyToken (подтверждение владения аккаунтом) ---
def invalidate_user_verify_tokens(user: User) -> None:
    TelegramVerifyToken.objects.filter(user=user, used_at__isnull=True).update(used_at=timezone.now())


def create_verify_token(user: User, expires_at) -> TelegramVerifyToken:
    return TelegramVerifyToken.objects.create(user=user, expires_at=expires_at)


def get_verify_token(token: str) -> Optional[TelegramVerifyToken]:
    return TelegramVerifyToken.objects.filter(token=token).select_related('user').first()


def get_user_by_telegram_id_excluding(telegram_id: str, exclude_user_id: int) -> Optional[User]:
    """Пользователь с данным реальным telegram_id, кроме указанного (для детекции
    коллизии при подтверждении владения)."""
    return User.objects.filter(telegram_id=str(telegram_id)).exclude(pk=exclude_user_id).first()


# --- Django-сессии (разлогин пользователя) ---
def logout_user_web_sessions(user: User) -> int:
    """Удаляет активные веб-сессии пользователя (смена веб-кредов, отклонение
    верификации, блокировка). Возвращает число удалённых."""
    removed = 0
    for session in Session.objects.filter(expire_date__gte=timezone.now()):
        if session.get_decoded().get('_auth_user_id') == str(user.id):
            session.delete()
            removed += 1
    return removed


# --- PendingWebCredentials (логин/пароль ждут подтверждения Telegram, 2026-11-13) ---
def create_pending_credentials(token, telegram_username, login, password_hash):
    return PendingWebCredentials.objects.create(
        token=token, telegram_username=telegram_username, login=login, password=password_hash)


def get_pending_credentials(token, max_age) -> Optional[PendingWebCredentials]:
    """Неиспользованные и не старше max_age (timedelta) — иначе None."""
    return PendingWebCredentials.objects.filter(
        token=token, used_at__isnull=True, created_at__gte=timezone.now() - max_age).first()


def use_pending_credentials(pending: PendingWebCredentials, user: User) -> User:
    """Поставить логин/пароль (хеш) на профиль и погасить токен."""
    from ._base import logger, actor
    User.objects.filter(pk=user.pk).update(login=pending.login, password=pending.password,
                                           web_credentials_set_at=timezone.now())
    PendingWebCredentials.objects.filter(pk=pending.pk).update(used_at=timezone.now())
    user.refresh_from_db()
    logger.info('UPDATE users: web credentials from registration login=%s → %s', pending.login, actor(user))
    return user


def find_web_login_users(identifier: str) -> list:
    """Кого человек мог иметь в виду в поле «логин»: логин, @ник Telegram или почта
    (без учёта регистра). Несколько разных людей — вернём всех, решает вызывающий."""
    from django.db.models import Q
    value = (identifier or '').strip()
    if not value:
        return []
    exact = list(User.objects.filter(login=value))
    if exact:
        return exact
    nick = value.lstrip('@')
    return list(User.objects.filter(Q(login__iexact=value) | Q(telegram_username__iexact=nick)
                                    | Q(email__iexact=value)).distinct()[:5])
