# `services.profile_conflicts`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/profile_conflicts.py`

> Расхождения анкеты с загруженными старыми базами (решение пользователя 2026-11-11).

| Публичное имя | Строка | Описание |
|---|---|---|
| `is_self_managed(user)` | 37 | Человек сам ведёт профиль: вошёл через настоящий Telegram или веб-логин. |
| `display(field, value)` | 60 |  |
| `sync_profile_from_base(operator, user, profile, base)` | 75 | Сверить существующий профиль со строкой базы; вернуть счётчики изменений. |
| `pending_conflicts(user)` | 107 |  |
| `resolve_conflicts(user, data)` | 144 | data: choice_<id> = current\|proposed\|custom, custom_<id> = текст. Возвращает ошибки по id. |
<!-- generated:end -->

## Когда использовать

## Заметки
