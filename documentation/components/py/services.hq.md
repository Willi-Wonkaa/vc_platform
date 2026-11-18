# `services.hq`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/hq.py`

> Штаб на день мероприятия (REQ-ROLE-002): назначение менеджером и проверка.

| Публичное имя | Строка | Описание |
|---|---|---|
| `assign(group, day, user, operator)` | 13 |  |
| `revoke(group, day, user, operator)` | 20 |  |
| `is_hq(user, group_id, day)` | 27 |  |
| `is_hq_today_anywhere(user)` | 33 |  |
| `hq_users(group_id, day)` | 39 |  |
| `group_hq(group)` | 43 | [(day, [users])] для страницы мероприятия, по датам. |
<!-- generated:end -->

## Когда использовать

## Заметки
