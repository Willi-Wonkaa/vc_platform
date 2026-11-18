# `services.hq`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/hq.py`

> Штаб на день мероприятия (REQ-ROLE-002): назначение менеджером и проверка.

| Публичное имя | Строка | Описание |
|---|---|---|
| `assign(group, day, user, operator)` | 16 |  |
| `revoke(group, day, user, operator)` | 23 |  |
| `is_hq(user, group_id, day)` | 44 |  |
| `is_hq_today_anywhere(user)` | 53 |  |
| `hq_users(group_id, day)` | 64 | Весь штаб дня: назначенные вручную + по функции, без дублей. |
| `group_hq(group)` | 72 | [(day, [users])] назначенных вручную — для страницы мероприятия, по датам. |
| `group_hq_by_function(group)` | 80 | {day: [users]} штаб «по функции» (REQ-ROLE-004) по дням смен позиций функции HQ. |
<!-- generated:end -->

## Когда использовать

## Заметки
