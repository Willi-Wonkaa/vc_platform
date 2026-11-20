# `data_controller.bot_queue`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/bot_queue.py`

> Доступ к данным: инфраструктура очередей бота — исходящие сообщения (`BotOutbox`) и отложенное снятие inline-кнопок (`PendingButtonRemoval`).

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_outbox(chat_id, text, apply_event)` | 18 |  |
| `fetch_pending_outbox(batch, max_attempts)` | 30 | Ожидающие, у которых наступил срок `send_after` (пустой срок — сразу). |
| `outbox_items(statuses, since)` | 39 | Записи очереди с данными статусами (для «Очереди оповещений», REQ-ADM-004); |
| `set_outbox_send_after(outbox_id, when, by)` | 48 | Новый срок ожидающей записи. True — запись была ожидающей и срок изменён. |
| `cancel_outbox(outbox_id, by)` | 56 | Отменить ожидающую запись (диспетчер её не отправит). True — отменена. |
| `mark_outbox_sent(outbox_id)` | 64 |  |
| `get_outbox(outbox_id)` | 68 |  |
| `save_outbox(item, update_fields)` | 72 | Сохраняет изменённые поля записи outbox (счётчик попыток/статус/ошибка). |
| `create_button_removal(chat_id, message_id, remove_at)` | 79 |  |
| `fetch_due_button_removals(batch)` | 83 |  |
| `delete_button_removal(removal_id)` | 89 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
