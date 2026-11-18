# `services.account_merge`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/account_merge.py`

> Объединение веб-регистрации со старым профилем при подтверждении Telegram.

| Публичное имя | Строка | Описание |
|---|---|---|
| `dedupe_user_records(user, operator)` | 71 | Схлопнуть дубли записей человека после слияния аккаунтов. |
| `is_web_registration(user)` | 88 |  |
| `find_merge_target(source, telegram_id, telegram_username)` | 92 | Старый профиль того же человека или None. |
| `merge_accounts(source, target, telegram_id, telegram_username)` | 105 |  |
| `resolve_telegram_login(telegram_id, telegram_username)` | 129 | Пришёл из Telegram (бот / вход через Telegram на сайте) — Telegram подтверждает |
| `get_or_create_telegram_user(telegram_id, telegram_username, first_name, last_name)` | 163 | Единая точка входа из Telegram: сначала свести аккаунты по username, затем |
| `merge_preview(first, second)` | 195 | Кто останется и какое значение каждого поля анкеты будет после объединения. |
| `admin_merge_accounts(operator, first, second)` | 226 | Объединить два аккаунта одного человека — только тех. админ. Возвращает оставшийся. |
<!-- generated:end -->

## Когда использовать

## Заметки
