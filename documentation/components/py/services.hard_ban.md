# `services.hard_ban`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/hard_ban.py`

> Стоп-лист «не работаем с …» (REQ-ROLE-005).

| Публичное имя | Строка | Описание |
|---|---|---|
| `normalize_username(value)` | 29 | «@Ivan_Petrov», «t.me/ivan_petrov» → «ivan_petrov». |
| `parse_usernames(text)` | 34 | Строка с никами через пробел/запятую/точку с запятой/новую строку → (валидные, невалидные), без дублей. |
| `add_usernames(text, note, added_by)` | 54 | Добавляет ники в стоп-лист. Если пользователь с таким ником уже есть — сразу связывает |
| `remove(ban_id, by)` | 71 |  |
| `entries()` | 79 |  |
| `find_for_telegram(telegram_id, username, remember)` | 87 | Запись стоп-листа для Telegram-отправителя или None. При совпадении по нику — запоминает |
| `is_user_banned(user)` | 109 | Пользователь платформы в стоп-листе: связан с записью, его telegram_id или ник в списке. |
| `is_username_banned(username)` | 123 | Ник в стоп-листе (веб-регистрация с этим ником не принимается). |
| `reply_interval_minutes()` | 129 |  |
| `bot_gate(telegram_id, username)` | 133 | Проверка апдейта бота. None — человек не в стоп-листе, апдейт обрабатывается как обычно. |
| `banned_telegram_ids()` | 148 |  |
| `reply_text()` | 152 | Стандартная отбивка — текст пользователь правит в `common/hard_banned.txt`. |
<!-- generated:end -->

## Когда использовать

## Заметки
