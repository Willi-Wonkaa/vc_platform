# `services.telegram_verify`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/telegram_verify.py`

> Подтверждение владения Telegram из личного кабинета («Подтвердить телеграм»).

| Публичное имя | Строка | Описание |
|---|---|---|
| `issue_verify_token(user)` | 30 | Создаёт одноразовый токен подтверждения для пользователя (вызывается из веб-ЛК). |
| `get_pending_token(token)` | 37 | Возвращает валидный (не использованный, не просроченный) токен или None. |
| `confirm_verify_token(token, telegram_id, telegram_username)` | 45 | Подтверждение «да, это мой аккаунт» (нажал в боте владелец реального Telegram). |
| `reject_verify_token(token)` | 102 | Подтверждение «нет, это не я»: гасим токен и завершаем активные веб-сессии |
<!-- generated:end -->

## Когда использовать

## Заметки
