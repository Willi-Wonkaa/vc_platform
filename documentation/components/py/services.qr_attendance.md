# `services.qr_attendance`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/qr_attendance.py`

> Персональный QR и ACL фактического входа/выхода; db.md, раздел QR.

| Публичное имя | Строка | Описание |
|---|---|---|
| `personal_token(user)` | 21 | Один постоянный 32-байтный ASCII-токен на пользователя, даже незаполненного. |
| `qr_matrix(token)` | 26 | Строго version 5-H, byte mode; URL и ФИО внутрь не добавляются. |
| `qr_modules(token)` | 37 | Матрица модулей без полей (рисунок полей задаёт qr_style). |
| `personal_qr_png_for_token(token)` | 44 |  |
| `personal_qr_png(user)` | 49 | PNG по токену в айдентике (qr_style): изображение не хранится в строке пользователя. |
| `can_scan(user)` | 54 | Право открыть сканер: менеджер, ТЛ либо отдельный активный доступ. |
| `can_mark_shift(user, shift)` | 61 | Просмотр всех смен не расширяет право отмечать чужие мероприятия. |
| `scan_context(operator, token)` | 112 | Мини-карточка без контактов: ФИО, незаконченные отметки и порядок смен. |
| `enroll_scanned_user(operator, token, shift_id)` | 157 | Ручное одобрение одной смены; при скором начале сразу фиксируется вход. |
| `mark_scan(operator, token, shift_id, action)` | 234 | Совместимый одиночный вход/выход без изменения уже сохранённого времени. |
| `commit_scan(operator, token, scan_ticket, changes)` | 251 | Закрытие окна: атомарно установить либо снять выбранные отметки. |
| `mark_scan_context(operator, token, shift_id, action, checked)` | 290 | Совместимость старого URL отметки с обедом, значком и снятием галочек. |
| `enroll_scan_context(operator, token, shift_id)` | 299 |  |
| `grant_scanner(operator, user, group)` | 312 | Выдать право сканирования мероприятия без изменения бизнес-роли. |
| `revoke_scanner(operator, grant_id)` | 320 | Отозвать назначение, сохранив историческую запись. |
<!-- generated:end -->

## Когда использовать

## Заметки
