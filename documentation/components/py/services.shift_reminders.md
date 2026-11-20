# `services.shift_reminders`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/shift_reminders.py`

> Напоминания волонтёрам о сменах в Telegram (через очередь bot_outbox).

| Публичное имя | Строка | Описание |
|---|---|---|
| `due_times(start_time, cfg)` | 34 | Момент отправки каждого напоминания для смены, начинающейся в start_time. |
| `reminder_text(kind, shift, cfg, lead, preview)` | 67 | Тексты — tg_bot/templates_text/notify/reminder_*.txt. В каждом — время смены и |
| `scanner_link_available()` | 97 |  |
| `scanner_link(user)` | 102 | Тим-лидеру перед сменой: вход без пароля сразу в сканер QR. Многоразовая, живёт час |
| `enqueue_due_shift_reminders(now)` | 154 | Ставит в очередь наступившие напоминания. Возвращает число отправленных. |
| `planned(now, until)` | 178 | Прогноз (REQ-ADM-004): какие напоминания уйдут до `until`, кому и когда — по тем же |
<!-- generated:end -->

## Когда использовать

## Заметки
