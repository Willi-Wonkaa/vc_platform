# `data_controller.application_pool`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/application_pool.py`

> Пул заявок на мероприятие (REQ-APP-003/004): CRUD заявок в пул и их дней.

| Публичное имя | Строка | Описание |
|---|---|---|
| `pool_requests_qs()` | 12 | Заявки в пул с людьми и днями. |
| `pool_days_qs()` | 18 |  |
| `get_pool_day(day_id)` | 23 |  |
| `get_active_pool_request(user_id, group_id)` | 27 |  |
| `pool_open_shifts_qs(group_id, today)` | 31 | Будущие смены с открытым набором в опубликованных позициях мероприятия |
| `save_pool_request(user, group, days, comment, source, operator)` | 43 | Создать активную заявку в пул или обновить существующую: дни заменяются, уже |
| `cancel_pool_request(request, operator)` | 68 | Отмена: незабранные дни удаляются, заявка — в статус «отменена». |
| `mark_pool_day_taken(day, taken_by, event, application)` | 79 |  |
| `release_pool_day(day, operator)` | 90 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
