# `services.web_credentials`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/web_credentials.py`

> Логин и пароль, введённые при веб-регистрации, когда Telegram уже в базе (2026-11-13).

| Публичное имя | Строка | Описание |
|---|---|---|
| `remember(telegram_username, login, password)` | 23 | Сохранить введённое и вернуть токен для deep-link бота. |
| `apply(token, telegram_id, telegram_username)` | 32 | (профиль \| None, ошибка \| None). Ошибки: invalid — токена нет/использован/устарел; |
| `pending_login(token)` | 51 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
