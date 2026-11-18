# `services.event_sheets`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/event_sheets.py`

> FaP: ACL, атомарный импорт, стабильные ID и явный обмен без скрытого overwrite.

| Публичное имя | Строка | Описание |
|---|---|---|
| `fingerprint(plan)` | 30 | Содержимое, без координат, предупреждений и вычисляемых фактов. |
| `current_plan(group)` | 50 | Включает ручные новые позиции/смены; ID выводятся из PK, а не имён/строк. |
| `import_workbook(operator, group, content, name)` | 209 |  |
| `import_workbook_rows(operator, group, content, name)` | 214 | Прежний импорт «строка ФиП = позиция» — для мероприятий, загруженных до 2026-11-13 |
| `import_by_functions(operator, group, plan, content, name)` | 222 | ФиП → функции мероприятия (решение 2026-11-13, services/fap_import.py): функция на |
| `import_plan(operator, group, plan, content, name)` | 247 |  |
| `repair_direction_import(operator, group)` | 298 | Исправляет прежний импорт без заявок/явки, сохраняя первую позицию направления. |
| `export_workbook(operator, group)` | 310 |  |
| `bind_team_leader(operator, assignment_id, user)` | 320 |  |
| `content_signature(plan)` | 331 | Проверка неизменённого исходника без ещё не записанных в Google ID. |
| `prepare_sheet_input(operator)` | 358 | Сетевые обращения и парсинг ДО начала транзакции записи мероприятия. |
| `apply_prepared_sheet(operator, group, prepared)` | 374 |  |
| `pull_google(operator, group)` | 379 |  |
| `push_google(operator, group)` | 388 | Медленный Google-вызов не держит SQLite write-lock всей платформы. |
<!-- generated:end -->

## Когда использовать

## Заметки
