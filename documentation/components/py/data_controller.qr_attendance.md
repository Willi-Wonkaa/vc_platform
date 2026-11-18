# `data_controller.qr_attendance`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/qr_attendance.py`

> Тонкий CRUD личных QR, прав сканирования и фактических отметок.

| Публичное имя | Строка | Описание |
|---|---|---|
| `user_qr(user)` | 7 | Лениво получить постоянный токен, не записывая его значение в лог. |
| `save_qr_tg_file(user, file_id, style)` | 15 | Запомнить file_id фото QR в Telegram (REQ-BOT-003). |
| `user_from_qr(token)` | 23 | Найти владельца токена; QR сам по себе не предоставляет права входа. |
| `scanner_grants_qs()` | 29 | Ленивый queryset для ACL и управления доступом. |
| `create_scanner_grant(user, event_group, assigned_by)` | 34 |  |
| `revoke_scanner_grant(grant, assigned_by)` | 41 |  |
| `shift_attendance_qs()` | 47 | Ленивый queryset фактических входов/выходов. |
| `create_shift_entry(user, shift, operator, at)` | 52 |  |
| `save_shift_exit(row, operator, at)` | 59 |  |
| `save_qr_participation(participation, hours, full_shift, operator)` | 67 | Явная отметка присутствия, отдельно от одобрения заявки. |
| `save_shift_attendance(row, entered_at, exited_at, operator)` | 78 | Изменить либо снять отметки, сохранив строку истории сканирования. |
| `revoke_shift_meal(user, shift, operator)` | 90 |  |
| `revoke_event_badge(user, group, operator)` | 96 |  |
| `shift_meals_qs()` | 102 |  |
| `event_badges_qs()` | 106 |  |
| `issue_shift_meal(user, shift, operator, at)` | 110 |  |
| `issue_event_badge(user, group, operator, at)` | 117 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
