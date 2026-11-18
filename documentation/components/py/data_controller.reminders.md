# `data_controller.reminders`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/reminders.py`

> Доступ к данным: напоминания о сменах (`ShiftReminder`) и согласия на обработку ПД (`UserConsent`). Правила (когда и кому слать, текст) — blog/services/shift_reminders.py и blog/services/consents.py.

| Публичное имя | Строка | Описание |
|---|---|---|
| `approved_shift_decisions_starting_between(start_from, start_to)` | 9 | Одобренные решения по сменам, которые начинаются в (start_from, start_to], |
| `team_lead_shifts_starting_between(start_from, start_to)` | 21 | [(тим-лидер функции, смена)] для смен, начинающихся в (start_from, start_to] — |
| `shift_reminder_kinds(user, shift)` | 35 |  |
| `create_shift_reminder(user, shift, kind, sent)` | 39 |  |
| `create_user_consent(user, source, document_url)` | 48 |  |
| `birthday_notice_exists(user, year, kind)` | 57 |  |
| `create_birthday_notice(user, year, kind)` | 62 |  |
| `create_dobro_hours_notice(user, event)` | 70 | Отметить, что о часах на Добро.ру по позиции написали. True — отметка новая (слать). |
| `save_dobro_hours_logged(event, logged, operator)` | 79 | Флаг «часы на Добро.ру выставлены» у позиции. |
<!-- generated:end -->

## Когда использовать

## Заметки
