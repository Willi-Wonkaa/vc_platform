# `services.telegram_auth`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/telegram_auth.py`

> Проверка Telegram WebApp `initData` (Mini App, db.md правило 8, architecture.md §2.1).

| Публичное имя | Строка | Описание |
|---|---|---|
| `validate_init_data(init_data, bot_token)` | 22 | Возвращает распарсенные поля `initData` (включая `user` как dict), если подпись |
| `validate_login_widget(data, bot_token)` | 61 | Проверка данных Telegram Login Widget (браузерный вход вне Mini App). |
<!-- generated:end -->

## Когда использовать

## Заметки
