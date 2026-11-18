# `data_controller.checkin`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/checkin.py`

> Тонкий CRUD отметки через бота: запросы волонтёров и переклички тим-лидеров.

| Публичное имя | Строка | Описание |
|---|---|---|
| `checkin_requests_qs()` | 8 |  |
| `create_checkin_request(user, shift, kind)` | 12 |  |
| `add_checkin_request_message(request, chat_id, message_id)` | 18 |  |
| `decide_checkin_request(request, status, operator)` | 22 | Зафиксировать решение; сообщения у получателей перепишет цикл бота (messages_synced=False). |
| `mark_checkin_messages_synced(request)` | 33 |  |
| `set_checkin_requests_muted(user, muted)` | 37 |  |
| `roll_calls_qs()` | 42 |  |
| `roll_call_entries_qs()` | 46 |  |
| `create_roll_call(shift, operator, chat_id, users)` | 50 |  |
| `save_roll_call(roll_call)` | 57 |  |
| `close_roll_calls(shift, operator)` | 63 | Прежние открытые переклички того же ТЛ по смене больше не обновляются. |
| `save_roll_call_entry(entry)` | 68 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
