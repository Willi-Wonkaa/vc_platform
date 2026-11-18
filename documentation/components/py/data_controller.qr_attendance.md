# `data_controller.qr_attendance`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/qr_attendance.py`

> Тонкий CRUD личных QR, прав сканирования и фактических отметок.

| Публичное имя | Строка | Описание |
|---|---|---|
| `user_qr(user)` | 7 | Лениво получить постоянный токен, не записывая его значение в лог. |
| `user_from_qr(token)` | 15 | Найти владельца токена; QR сам по себе не предоставляет права входа. |
| `scanner_grants_qs()` | 21 | Ленивый queryset для ACL и управления доступом. |
| `create_scanner_grant(user, event_group, assigned_by)` | 26 |  |
| `revoke_scanner_grant(grant, assigned_by)` | 33 |  |
| `shift_attendance_qs()` | 39 | Ленивый queryset фактических входов/выходов. |
| `create_shift_entry(user, shift, operator, at)` | 44 |  |
| `save_shift_exit(row, operator, at)` | 51 |  |
| `save_qr_participation(participation, hours, full_shift, operator)` | 59 | Явная отметка присутствия, отдельно от одобрения заявки. |
| `save_shift_attendance(row, entered_at, exited_at, operator)` | 70 | Изменить либо снять отметки, сохранив строку истории сканирования. |
| `revoke_shift_meal(user, shift, operator)` | 82 |  |
| `revoke_event_badge(user, group, operator)` | 88 |  |
| `shift_meals_qs()` | 94 |  |
| `event_badges_qs()` | 98 |  |
| `issue_shift_meal(user, shift, operator, at)` | 102 |  |
| `issue_event_badge(user, group, operator, at)` | 109 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
