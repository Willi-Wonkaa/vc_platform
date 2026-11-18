# /wishes/<int:wish_id>/edit/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `volunteer_wish_edit` → `/wishes/<int:wish_id>/edit/` |
| Вьюха | `blog.views.volunteer_wishes.volunteer_wish_edit` (`blog/views/volunteer_wishes.py:60`) |
| Шаблоны | `blog/volunteer_wish_form.html`<br>`blog/partials/_volunteer_wish_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `login_required`, `can_edit_wish` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [modal-form](../components/ui/modal-form.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `can_edit_wish` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`update_wish` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`users_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`volunteer_wishes_qs` ([data_controller.volunteer_wishes](../components/py/data_controller.volunteer_wishes.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
