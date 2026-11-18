# Забрать желающего в смену

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `volunteer_wish_take_shift` → `/wishes/<int:wish_id>/take-shift/` |
| Вьюха | `blog.views.volunteer_wishes.volunteer_wish_take_shift` (`blog/views/volunteer_wishes.py:118`) |
| Шаблоны | `blog/volunteer_wish_form.html`<br>`blog/partials/_volunteer_wish_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `login_required` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [modal-form](../components/ui/modal-form.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `default_shift` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`shift_choices` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`take_wish_into_shift` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`volunteer_wishes_qs` ([data_controller.volunteer_wishes](../components/py/data_controller.volunteer_wishes.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Забрать желающего в конкретную смену: человек сразу получает одобренную заявку и попадает в
таблицу явки.

## Что видит пользователь

Модалку «Забрать в смену: имя» с выбором смены (предвыбрана наиболее подходящая) и роли.
Если подходящих смен нет — форма без вариантов (`has_shifts = False`).

## Действия и куда они ведут

- «Сохранить» → «„имя“ — в смене, заявка одобрена.», строка становится «Забрали»; возврат по
  `next` или в [табличку](volunteer_wishes.md).
- Ошибки: «Человека нет на платформе и не указано ФИО — привяжите аккаунт или впишите ФИО через ✎.»,
  «Такой роли нет в плане этой смены.»

## Бизнес-правила

- Доступ — тимлид или менеджер; список смен ограничен правами оператора (`shift_choices`) и,
  если передано, мероприятием `group`.
- Решение — одобрение заявки на выбранную смену (`take_wish_into_shift`); оповещения — как при
  одобрении, см. [каталог оповещений](../notifications.md) (не проверено).

## UX: известные проблемы и идеи

- Для человека без аккаунта нужен лишний шаг через «✎» (вписать ФИО).
