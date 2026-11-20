# `services.notification_queue`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/notification_queue.py`

> Очередь оповещений для техадмина (REQ-ADM-004; documentation/specs/admin.md).

| Публичное имя | Строка | Описание |
|---|---|---|
| `shorten(text, limit)` | 53 | Текст без HTML в одну строку; длинный — «текст текст.....». |
| `QueueItem` | 62 |  |
| `outbox_kind(item)` | 113 | Тип записи bot_outbox для показа (пустой kind: с кнопкой «Подать заявку» — рассылка, иначе прочее). |
| `collect(now, user_ids, kind, include_history)` | 181 | Вся лента (очередь + прогноз), отфильтрованная и отсортированная по времени прихода. |
| `listing(user_ids, kind, include_history, limit)` | 194 | Для страницы: первые `limit` элементов ленты и общее число. |
| `parse_limit(value)` | 200 |  |
| `parse_user_ids(values)` | 207 |  |
| `kind_choices()` | 211 |  |
| `picker_preselect(user_ids)` | 215 | Выбранные в фильтре люди для `data-preselect` user-picker: JSON [{id,label}]. |
| `send_now(key, by)` | 223 | «Отправить сейчас». Очередь — срок «сейчас»; запланированное — в очередь сразу с |
| `cancel(outbox_id, by)` | 237 |  |
| `parse_when(date_str, time_str, now)` | 241 | Дата `YYYY-MM-DD` + время `HH:MM` по Москве → aware; пусто — «сейчас». |
| `add_manual(user_ids, text, when, by)` | 256 | Поставить сообщение выбранным людям к сроку `when`. → {'queued': n, 'skipped': [ФИО без Telegram]}. |
<!-- generated:end -->

## Когда использовать

## Заметки
