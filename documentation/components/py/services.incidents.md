# `services.incidents`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/incidents.py`

> Инциденты для раздела «Главное» менеджера — чек-лист того, что требует внимания (коллизии Telegram-аккаунтов, идущие/скоро начинающиеся мероприятия, запросы верификации для справки ПГАС). См. Incident в blog/models.py.

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_incident(kind, text, related_user, related_event)` | 14 |  |
| `get_or_create_event_ongoing_incident(event)` | 18 | Идемпотентно: одно мероприятие — один открытый инцидент типа `event_ongoing` |
| `sync_ongoing_event_incidents()` | 32 | Пересчитывает инциденты `event_ongoing`: создаёт для мероприятий, у которых |
| `get_open_incidents()` | 54 |  |
| `resolve_incident(incident_id, by)` | 63 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
