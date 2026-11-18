# `services.event_functions`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/event_functions.py`

> Функции мероприятия при ручном создании: мероприятие → функции → позиции.

| Публичное имя | Строка | Описание |
|---|---|---|
| `add_function(operator, group, category, name)` | 24 | Добавить функцию в мероприятие: из пула или новую (она попадает в пул). |
| `functions_overview(group, events)` | 35 | Функции мероприятия по порядку и их позиции; позиции без функции — отдельно. |
| `remember_position(event, category, operator)` | 59 | Название позиции — в пул её функции (подсказка для следующих мероприятий). |
<!-- generated:end -->

## Когда использовать

## Заметки
