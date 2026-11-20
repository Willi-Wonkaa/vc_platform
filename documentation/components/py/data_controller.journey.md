# `data_controller.journey`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/journey.py`

> Доступ к данным: граф пользовательских путей (REQ-STAT-002/003). Техническая аналитика — изменения построчно в vc.db не логируются.

| Публичное имя | Строка | Описание |
|---|---|---|
| `interactions_since(last_id, limit)` | 9 |  |
| `get_journey_cursor()` | 13 |  |
| `set_journey_cursor(last_id)` | 18 |  |
| `last_journey_step(ident)` | 26 |  |
| `create_journey_steps(rows)` | 30 |  |
| `journey_steps_without_role(limit)` | 34 | Шаги, сохранённые до миграции 0088 без роли: (user_id, [pk…]) по людям. |
| `set_journey_steps_role(pks, role)` | 43 |  |
| `journey_steps_rows(date_from, date_to, roles, limit)` | 47 | REQ-STAT-003: последние `limit` шагов за период (даты включительно), новые первыми: |
| `person_journey_steps(user_id, date_from, date_to, limit)` | 56 | Шаги одного человека за период по времени (профиль или его ident 'u<id>'). |
| `journey_atomic()` | 63 |  |
| `user_by_pk(pk)` | 67 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
