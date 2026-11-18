# `services.application_pool`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/application_pool.py`

> Пул заявок на мероприятие (REQ-APP-003/004).

| Публичное имя | Строка | Описание |
|---|---|---|
| `open_days(group)` | 23 | Даты будущих смен с открытым набором в опубликованных позициях мероприятия. |
| `my_request(user, group)` | 29 |  |
| `request_day_list(request)` | 33 |  |
| `submit_request(user, group, days, comment, source)` | 37 | Подать заявку в пул (или изменить дни/комментарий существующей). |
| `cancel_request(user, request)` | 58 | Отмена своей заявки в пул. |
| `can_view_pool(user, group_id)` | 69 | Менеджер/тех. админ, тимлид позиции этого мероприятия, временный тимлид этого мероприятия. |
| `viewer_positions(user, group)` | 80 | Позиции, на которые пользователь может «забирать»: свои (тимлид) или все (менеджер). |
| `taken_label(pd)` | 92 |  |
| `view_for_days(days)` | 104 | REQ-APP-004: вид таблицы пула по фильтру дней — «по дням» по умолчанию и для одного дня, |
| `pool_rows(group, view, days, hide_taken, query, viewer)` | 110 | Строки таблицы пула. `view`: 'request' — строка на заявку, 'day' — на каждый день. |
| `pending_overview(viewer)` | 159 | Страница «Заявки» (REQ-APP-005): мероприятия, где в пуле есть незабранные дни, — |
| `take_days(viewer, group, event, pool_days)` | 182 | «Забрать»: дни пула -> заявка на позицию `event` с одобренными решениями по её сменам |
| `return_to_pool(viewer, pool_day)` | 230 | «Вернуть в пул» — забравший тимлид или менеджер. Возвращает код ошибки или None. |
<!-- generated:end -->

## Когда использовать

## Заметки
