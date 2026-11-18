# `data_controller.auth_tokens`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/auth_tokens.py`

> Доступ к данным: одноразовые токены Telegram-входа/верификации и веб-сессии.

| Публичное имя | Строка | Описание |
|---|---|---|
| `invalidate_user_auth_tokens(user)` | 17 | Гасит одноразовые ссылки входа (многоразовые ссылки сканера живут своё время). |
| `create_auth_token(user, expires_at, reusable)` | 22 |  |
| `get_auth_token(token)` | 26 |  |
| `invalidate_user_verify_tokens(user)` | 31 |  |
| `create_verify_token(user, expires_at)` | 35 |  |
| `get_verify_token(token)` | 39 |  |
| `get_user_by_telegram_id_excluding(telegram_id, exclude_user_id)` | 43 | Пользователь с данным реальным telegram_id, кроме указанного (для детекции |
| `logout_user_web_sessions(user)` | 50 | Удаляет активные веб-сессии пользователя (смена веб-кредов, отклонение |
| `create_pending_credentials(token, telegram_username, login, password_hash)` | 62 |  |
| `get_pending_credentials(token, max_age)` | 67 | Неиспользованные и не старше max_age (timedelta) — иначе None. |
| `use_pending_credentials(pending, user)` | 73 | Поставить логин/пароль (хеш) на профиль и погасить токен. |
| `find_web_login_users(identifier)` | 84 | Кого человек мог иметь в виду в поле «логин»: логин, @ник Telegram или почта |
<!-- generated:end -->

## Когда использовать

## Заметки
