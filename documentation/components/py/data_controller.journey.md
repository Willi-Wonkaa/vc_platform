# `data_controller.journey`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/journey.py`

> Доступ к данным: граф пользовательских путей (REQ-STAT-002). Техническая аналитика — изменения построчно в vc.db не логируются.

| Публичное имя | Строка | Описание |
|---|---|---|
| `interactions_since(last_id, limit)` | 9 |  |
| `get_journey_cursor()` | 13 |  |
| `set_journey_cursor(last_id)` | 18 |  |
| `last_journey_step(ident)` | 26 |  |
| `create_journey_steps(rows)` | 30 |  |
| `add_journey_edge(day, role, from_source, from_step, to_source, to_step, n)` | 34 |  |
| `journey_edges_qs()` | 42 |  |
| `journey_steps_qs()` | 46 |  |
| `journey_atomic()` | 50 |  |
| `user_by_pk(pk)` | 54 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
