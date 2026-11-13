from django.contrib.auth.backends import BaseBackend

from data_base import data_controller as dc


class WebLoginBackend(BaseBackend):
    """Аутентификация по login/password для Web Platform (см. architecture.md 2.1)."""

    def authenticate(self, request, login=None, password=None, **kwargs):
        """В поле «логин» люди пишут и логин, и @ник Telegram, и почту (2026-11-13) —
        подходит любой, если пароль совпал ровно у одного из найденных аккаунтов."""
        if not login or not password:
            return None
        matched = [u for u in dc.find_web_login_users(login)
                   if u.has_usable_password() and u.check_password(password)]
        return matched[0] if len(matched) == 1 else None

    def get_user(self, user_id):
        return dc.get_user_by_id(user_id)


class TelegramWebAppBackend(BaseBackend):
    """Вход в TG Mini App по проверенному Telegram `initData` (architecture.md §2.1) —
    без пароля. Сам `authenticate()` не вызывается напрямую (пользователь уже найден/создан
    в `views.webapp_auth` через `data_controller`); backend нужен только для `django.contrib.auth.login`,
    чтобы указать явный `backend=` и для последующего `get_user` по сессии."""

    def authenticate(self, request, **kwargs):
        return None

    def get_user(self, user_id):
        return dc.get_user_by_id(user_id)
