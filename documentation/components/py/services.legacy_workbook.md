# `services.legacy_workbook`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/legacy_workbook.py`

> Чтение листа «База» без обращений к БД и без исполнения формул Excel.

| Публичное имя | Строка | Описание |
|---|---|---|
| `key(value)` | 13 |  |
| `phone_key(value)` | 34 |  |
| `text(value)` | 39 |  |
| `phone_number(value)` | 43 |  |
| `yes_no(value)` | 49 |  |
| `column_day(header, year)` | 54 | Дата колонки: «24.09», «24.09.2026» или «24 сентября». Нет явной даты — |
| `column_group(header)` | 72 |  |
| `value_key(value)` | 85 | Ключ уникального значения ячейки: регистр, ё/е, тире и пробелы не важны. |
| `split_code(value)` | 92 | «7.2 - Ассистент…» → ('7.2', 'Ассистент…'); без кода — ('', текст). |
| `position_name(value)` | 102 |  |
| `read_legacy_workbook(content)` | 108 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
