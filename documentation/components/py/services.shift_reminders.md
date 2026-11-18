# `services.shift_reminders`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/shift_reminders.py`

> Напоминания волонтёрам о сменах в Telegram (через очередь bot_outbox).

| Публичное имя | Строка | Описание |
|---|---|---|
| `due_times(start_time, cfg)` | 34 | Момент отправки каждого напоминания для смены, начинающейся в start_time. |
| `reminder_text(kind, shift, cfg, lead)` | 67 | Тексты — tg_bot/templates_text/notify/reminder_*.txt. В каждом — время смены и |
| `scanner_link(user)` | 95 | Тим-лидеру перед сменой: вход без пароля сразу в сканер QR. Многоразовая, живёт час |
| `enqueue_due_shift_reminders(now)` | 121 | Ставит в очередь наступившие напоминания. Возвращает число отправленных. |
<!-- generated:end -->

## Когда использовать

## Заметки
