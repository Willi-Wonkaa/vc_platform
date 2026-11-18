# `services.google_sheets`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/google_sheets.py`

> Google Sheets REST: только разрешённые Google URL, ключи не попадают в HTML/логи.

| Публичное имя | Строка | Описание |
|---|---|---|
| `parse_sheet_url(value)` | 31 |  |
| `encrypt_key(info)` | 46 |  |
| `decrypt_key(value)` | 50 |  |
| `save_credentials(operator, content)` | 57 |  |
| `grid_to_xlsx(payload)` | 91 | Только выбранная вкладка «Смены»; скрытые ID берутся из DeveloperMetadata. |
| `xlsx_update_requests(content, sheet_id, original)` | 158 | Один атомарный batch: значения, стили, merges, размеры и ID, без новых вкладок. |
| `GoogleSheetClient` | 250 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
