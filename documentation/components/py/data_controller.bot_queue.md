# `data_controller.bot_queue`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/bot_queue.py`

> Доступ к данным: инфраструктура очередей бота — исходящие сообщения (`BotOutbox`) и отложенное снятие inline-кнопок (`PendingButtonRemoval`).

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_outbox(chat_id, text, apply_event)` | 15 |  |
| `fetch_pending_outbox(batch, max_attempts)` | 19 |  |
| `mark_outbox_sent(outbox_id)` | 25 |  |
| `get_outbox(outbox_id)` | 29 |  |
| `save_outbox(item, update_fields)` | 33 | Сохраняет изменённые поля записи outbox (счётчик попыток/статус/ошибка). |
| `create_button_removal(chat_id, message_id, remove_at)` | 40 |  |
| `fetch_due_button_removals(batch)` | 44 |  |
| `delete_button_removal(removal_id)` | 50 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
