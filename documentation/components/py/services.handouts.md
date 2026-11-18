# `services.handouts`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/handouts.py`

> Общие операции выдачи для QR и таблицы позиции; данные только через контроллер.

| Публичное имя | Строка | Описание |
|---|---|---|
| `meal_slots_map(shift_ids)` | 14 | {shift_id: [{'id', 'title'}]} одним запросом; у смены без слотов — виртуальный «Обед» (id=None). |
| `change_handout(user, shift, operator, kind, checked, at, slot_id)` | 39 | Применить состояние выдачи после проверки вызывающим сервисом участия и ACL. |
| `position_handouts(event)` | 60 | Два запроса на всю позицию вместо запросов для каждой строки каждой смены. |
| `meal_cells(user_id, slots, meals)` | 69 | Группа галочек строки: [{'slot': {...}, 'checked': bool}] для шаблона. |
| `has_default_meal(user, shift)` | 74 | Бот-чек-ин: «поел» = выдан первый приём пищи смены. |
| `set_meal_slots(operator, shift, titles)` | 81 | REQ-EVT-004: привести список слотов смены к titles (порядок = порядок строк). |
| `set_participation_handout(operator, participation_id, kind, checked, slot_id)` | 112 |  |
| `presence_stats(rows)` | 126 | Явка и обед смены по строкам таблицы набора (только принятые на смену). |
<!-- generated:end -->

## Когда использовать

## Заметки
