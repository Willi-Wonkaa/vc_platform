# `data_controller.volunteer_wishes`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/volunteer_wishes.py`

> Табличка желающих: тонкий CRUD строк `volunteer_wishes`.

| Публичное имя | Строка | Описание |
|---|---|---|
| `volunteer_wishes_qs()` | 12 | Ленивый queryset строк таблички с авторами и отметками «забрал». |
| `get_volunteer_wish(wish_id)` | 18 |  |
| `create_volunteer_wish(added_by)` | 22 |  |
| `update_volunteer_wish(wish, operator)` | 31 |  |
| `set_volunteer_wish_taken(wish, taken, event_group, shift, operator)` | 39 | Поставить (taken=True; мероприятие/смена — необязательно) или снять отметку «забрали». |
| `delete_volunteer_wishes(wishes, operator)` | 53 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
