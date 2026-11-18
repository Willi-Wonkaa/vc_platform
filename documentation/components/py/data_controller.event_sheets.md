# `data_controller.event_sheets`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/event_sheets.py`

> CRUD связи FaP, планов, назначений и зашифрованной Google-интеграции.

| Публичное имя | Строка | Описание |
|---|---|---|
| `event_directions_qs()` | 10 |  |
| `sheet_positions_qs()` | 14 |  |
| `sheet_days_qs()` | 18 |  |
| `sheet_shifts_qs()` | 22 |  |
| `sheet_leaders_qs()` | 26 |  |
| `zone_responsibles_qs()` | 30 |  |
| `event_sheet_links_qs()` | 34 |  |
| `google_sheets_connection()` | 38 |  |
| `save_google_sheets_connection(encrypted, email, operator)` | 42 |  |
| `save_event_sheet_link(group)` | 50 |  |
| `save_sheet_direction(group, source_key, name, order)` | 56 |  |
| `save_sheet_position(group, direction, source_key, name, order, is_lead, existing_event)` | 62 |  |
| `save_sheet_day(position, day, work, checks, quantities)` | 74 |  |
| `save_sheet_shift(position_day, source_key, label, start, end, count, checkin, checkout, order, existing_shift)` | 82 |  |
| `sync_sheet_staff(direction, position, names, kind)` | 95 |  |
| `bind_sheet_leader_record(assignment, user, operator)` | 116 |  |
| `refresh_sheet_leader_staff(group_id)` | 123 |  |
| `delete_sheet_shift_records(queryset)` | 142 |  |
| `delete_sheet_position_records(queryset)` | 148 |  |
| `delete_empty_sheet_days(queryset)` | 154 |  |
| `delete_unused_sheet_directions(group, keep_keys)` | 159 |  |
| `consolidate_sheet_directions(group, plan)` | 169 |  |
| `create_event_function(group, name, operator)` | 199 | Функция, добавленная в мероприятие вручную (та же таблица, что блоки ФиП). |
| `create_group_function_event(group, title, operator)` | 208 | Функция мероприятия как запись Event (позиция = функция). |
| `save_function_shift(event, day, start, end, needed, operator)` | 216 | Смена функции на день: одна на (функция, день); обновляет время и потребность. |
| `users_by_full_name(first, last)` | 229 | Люди с таким именем и фамилией (без учёта регистра и ё/е; порядок слов любой). |
<!-- generated:end -->

## Когда использовать

## Заметки
