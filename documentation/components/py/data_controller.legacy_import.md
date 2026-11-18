# `data_controller.legacy_import`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/legacy_import.py`

> Тонкий CRUD загрузки старой базы; все изменения аудируются.

| Публичное имя | Строка | Описание |
|---|---|---|
| `legacy_identities_qs()` | 6 |  |
| `legacy_shifts_qs()` | 10 |  |
| `create_legacy_identity(key, user, reported_age, operator)` | 14 |  |
| `complete_legacy_user(user, fields, operator)` | 21 |  |
| `create_legacy_group(title, operator)` | 28 |  |
| `create_legacy_position(group, title, operator)` | 35 |  |
| `create_legacy_shift(event, day, at, source_key, header, operator)` | 41 |  |
| `ensure_legacy_application(user, event, shift, description, operator)` | 48 |  |
| `ensure_legacy_comment(user, source, text, operator)` | 64 |  |
| `ensure_legacy_participation(user, shift, operator)` | 71 |  |
| `ensure_legacy_decision(application, shift, operator)` | 78 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
