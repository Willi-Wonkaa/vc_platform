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
| `revoke_shift_meal(user, shift, operator, slot)` | 90 |  |
| `revoke_event_badge(user, group, operator)` | 96 |  |
| `shift_meals_qs()` | 102 |  |
| `event_badges_qs()` | 106 |  |
| `issue_shift_meal(user, shift, operator, at, slot)` | 110 |  |
| `shift_meal_slots_qs()` | 117 |  |
| `default_meal_slot(shift)` | 121 | Слот «Обед» по умолчанию: создаётся лениво, если у смены слотов ещё нет (REQ-EVT-004). |
| `create_meal_slot(shift, title, position, operator)` | 131 |  |
| `save_meal_slot_position(slot, position)` | 137 |  |
| `delete_meal_slot(slot, operator)` | 144 |  |
| `issue_event_badge(user, group, operator, at)` | 150 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
