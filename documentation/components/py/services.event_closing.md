# `services.event_closing`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/event_closing.py`

> Завершение позиций (REQ-EVT-003): одна позиция — для `event_close`, пачкой — для «Закрыть всё мероприятие». Достижения и пересчёт — тут, чтобы обе вьюхи вели себя одинаково.

| Публичное имя | Строка | Описание |
|---|---|---|
| `finish_position(event, people_helped, operator)` | 10 | Завершить позицию: статус, лог, достижения «был на меро», пересчёт участникам с явкой. |
| `unfinished_positions(group)` | 23 | Незавершённые позиции мероприятия с чеклистом: [{'event', 'checklist'}]. |
| `close_group_positions(operator, group, people_helped_by_event)` | 29 | Завершить все готовые позиции с числом people_helped; остальные пропустить. |
<!-- generated:end -->

## Когда использовать

## Заметки
