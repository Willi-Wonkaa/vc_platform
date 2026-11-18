# `services.report_exports`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/report_exports.py`

> Сырые построчные выгрузки и данные для отчётов-документов (reports_template.md §2.1, §2.2, §4, §5).

| Публичное имя | Строка | Описание |
|---|---|---|
| `applications_rows(date_from, date_to, event_ids)` | 28 | Сырая построчная выгрузка заявок (reports_template.md §2.1). |
| `events_rows(date_from, date_to, event_ids)` | 84 | Сырая построчная выгрузка мероприятий (reports_template.md §2.2). |
| `event_report(event_id)` | 130 | Данные для отчёта по одному мероприятию (reports_template.md §4). |
| `dobro_logging_report(date_from, date_to, event_ids, show_logged)` | 192 | Отчёт простановки часов на Добро.ру в двух разрезах (reports_template.md §5, |
| `build_period_workbook(date_from, date_to, event_ids, scope_mode, compare_mode)` | 274 | Книга отчёта за охват: по ЛИСТУ на каждую экранную таблицу ERP-раздела |
| `build_event_workbook(event_id)` | 363 | Книга отчёта по одному мероприятию (reports_template.md §4 Excel-версия). |
| `dobro_matrix_data(date_from, date_to, event_ids, show_logged)` | 413 | Данные для матричных листов простановки Добро.ру (reports_template.md, |
| `build_dobro_workbook(date_from, date_to, event_ids, show_logged)` | 487 | Книга простановки часов на Добро.ру — 4 листа (reports_template.md, |
<!-- generated:end -->

## Когда использовать

## Заметки
