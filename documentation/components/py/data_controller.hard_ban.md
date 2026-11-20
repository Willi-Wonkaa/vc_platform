# `data_controller.hard_ban`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/hard_ban.py`

> Доступ к данным: стоп-лист `HardBan` (REQ-ROLE-005). Только CRUD и простые фильтры; нормализация ников, матчинг и правила — в `blog/services/hard_ban.py`.

| Публичное имя | Строка | Описание |
|---|---|---|
| `hard_bans_qs()` | 9 |  |
| `get_hard_ban(ban_id)` | 13 |  |
| `find_hard_bans(telegram_id, username, user)` | 17 | Записи, совпадающие хотя бы по одному признаку (id, ник — без учёта регистра, пользователь). |
| `hard_ban_usernames(usernames)` | 29 |  |
| `hard_banned_telegram_ids()` | 33 | Все известные telegram_id из стоп-листа: записанные в записи и у связанных пользователей. |
| `create_hard_ban(telegram_username, note, added_by, user, telegram_id)` | 41 |  |
| `update_hard_ban(ban, fields)` | 49 |  |
| `delete_hard_ban(ban, by)` | 55 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
