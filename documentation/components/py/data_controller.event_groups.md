# `data_controller.event_groups`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/event_groups.py`

> Тонкий доступ к мероприятиям верхнего уровня; позиции остаются в events.py.

| Публичное имя | Строка | Описание |
|---|---|---|
| `event_groups_qs()` | 6 | Ленивый queryset мероприятий для форм, списков и сводок. |
| `save_event_group(group, managers, assigned_by)` | 11 | Сохранить название мероприятия и выбранных менеджеров без изменения их ролей. |
| `archived_event_groups_qs()` | 20 |  |
| `get_archived_event_group(pk)` | 25 |  |
| `set_event_group_archived(group, archived_at, operator)` | 30 | archived_at=None — вернуть из архива. |
| `archived_group_participant_ids(group)` | 38 |  |
| `delete_event_group_completely(group)` | 44 | Окончательное удаление: позиции (каскадом смены, заявки, явка), затем мероприятие. |
<!-- generated:end -->

## Когда использовать

## Заметки
