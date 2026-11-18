# `services.import_applications`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/import_applications.py`

> Импорт заявок из Excel (архитектура.md 4.2, db.md раздел applications).

| Публичное имя | Строка | Описание |
|---|---|---|
| `parse_excel(file, fixed_event)` | 63 | Возвращает превью: {'rows': [...], 'errors': [...], 'mismatched_titles': [...]}. |
| `refresh_missing_events(rows)` | 169 | Пересчитывает `event_id`/`event_missing` для строк, у которых меро раньше не |
| `commit_import(rows)` | 267 | Создаёт мероприятия (если отсутствуют), Application и User из превью-строк. |
<!-- generated:end -->

## Когда использовать

## Заметки
