# `services.legacy_migration`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/legacy_migration.py`

> Поэтапная миграция старых баз (documentation/legacy-migration.md).

| Публичное имя | Строка | Описание |
|---|---|---|
| `detect_base_year(file_name, headers, default)` | 49 | Год базы: из имени файла, иначе самый частый явный год в заголовках колонок. |
| `workbook_kind(content)` | 62 | «base» (есть лист «База»), «fap» (есть лист «Смены») или None — по названиям |
| `guess_year(file_name, default)` | 84 |  |
| `upload_base(operator, content, file_name, year)` | 91 | Сохранить файл и колонки базы. Ничего не меняет в профилях и мероприятиях. |
| `pending_people_rows(base)` | 117 | Строки базы, ещё не связанные с аккаунтами (повтор/догрузка начинается с них). |
| `new_people_result()` | 123 |  |
| `load_people_rows(operator, base, rows, known, result)` | 127 | Порция строк базы → аккаунты. known — контакты → User между порциями. |
| `finish_people(operator, base, result)` | 168 |  |
| `load_people(operator, base)` | 176 | Анкеты и комментарии строк базы за один раз (фоновая задача — порциями). |
| `column_group(column)` | 191 | Живое мероприятие колонки или None (не привязана / мероприятие удалено). |
| `create_event_from_columns(operator, base, column_ids, title, group)` | 202 |  |
| `set_column(operator, column)` | 219 |  |
| `document_plan(document)` | 257 | Разобранный план ФиП. У файлов, загруженных до библиотеки (0049), плана нет — |
| `fap_title(file_name)` | 273 | «Ночной 2026 - Функции и позиции .xlsx» → «Ночной 2026». |
| `upload_fap_files(operator, files, default_year)` | 280 | Положить файлы ФиП в библиотеку. Каждый файл проверяется отдельно: |
| `apply_fap(operator, document, group)` | 304 | Привязать документ библиотеки к мероприятию и создать позиции/смены. |
| `attach_fap(operator, group, content, file_name)` | 331 | Загрузить ФиП сразу в мероприятие (новая версия): файл хранится всегда. |
| `fap_choices()` | 344 | Варианты «ФиП · день» для таблицы сопоставления колонок базы. |
| `suggest_fap(column, choices)` | 356 | Подсказка ФиП по дате колонки: единственный файл с этим днём. |
| `map_columns_to_fap(operator, base, choices)` | 365 | choices: {column_id: 'doc_id\|YYYY-MM-DD' или ''}. Колонка получает мероприятие |
| `suggest(raw, hints)` | 437 | Подсказка позиции: код ФиП сужает выбор, затем ближайший текст строк ФиП. |
| `new_position_title(raw)` | 470 |  |
| `mapping_table(group)` | 478 | Уникальные значения всех колонок мероприятия с числом людей по колонкам. |
| `save_mappings(operator, group, items)` | 511 | items: key, raw, target ('' \| 'skip' \| id функции мероприятия \| 'pool:<id функции |
| `column_state(column, mappings)` | 567 |  |
| `hub_overview()` | 609 | Хаб: базы по годам, мероприятия из баз и что ещё не загружено (с причинами). |
| `base_overview(base)` | 645 |  |
| `function_options(group)` | 671 | Функции для выбора: сначала функции этого мероприятия, затем остальной пул. |
| `migration_preview(group)` | 678 | Пререндер итога (решение 2026-11-13), как страница мероприятия: функции ФиП → |
| `group_page(group)` | 716 |  |
| `overlaps(group, limit)` | 738 | Люди с пересекающимися по времени сменами разных позиций мероприятия. |
| `group_overview(group)` | 765 |  |
| `new_columns_result()` | 828 |  |
| `prepare_column(column)` | 832 | Проверить готовность и собрать строки базы с ячейкой этой колонки. |
| `load_column_rows(operator, context, rows, result, affected)` | 843 | Порция ячеек колонки: создать/перенести участия по сопоставлению. |
| `finish_column(operator, context)` | 888 |  |
| `recalc_affected(affected)` | 892 |  |
| `load_columns(operator, columns)` | 899 | Загрузить готовые колонки за один раз (фоновая задача — порциями). |
| `unload_column(operator, column)` | 932 | Откат колонки: удаляется только созданное ею; правленое сотрудниками остаётся. |
<!-- generated:end -->

## Когда использовать

## Заметки
