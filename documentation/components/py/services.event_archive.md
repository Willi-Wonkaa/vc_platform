# `services.event_archive`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/event_archive.py`

> Удаление мероприятия менеджером — через архив на сутки (решение 2026-11-12).

| Публичное имя | Строка | Описание |
|---|---|---|
| `purge_at(group)` | 29 |  |
| `archive_event_group(operator, group)` | 33 |  |
| `restore_event_group(operator, group)` | 39 |  |
| `archived_groups()` | 45 |  |
| `purge_expired(now)` | 50 | Окончательно удалить мероприятия, пролежавшие в архиве дольше ARCHIVE_TTL. |
<!-- generated:end -->

## Когда использовать

## Заметки
