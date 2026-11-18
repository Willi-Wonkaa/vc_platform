# /events/<int:event_id>/shifts/<int:shift_id>/meals/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `shift_meal_slots` → `/events/<int:event_id>/shifts/<int:shift_id>/meals/` |
| Вьюха | `blog.views.events.shift_meal_slots` (`blog/views/events.py:908`) |
| Шаблоны | `blog/category_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `login_required`, `can_process_applications` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`event_shifts_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`meal_slots_map` ([services.handouts](../components/py/services.handouts.md))<br>`set_meal_slots` ([services.handouts](../components/py/services.handouts.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Задать приёмы пищи смены (обед 1, обед 2, ужин…) — по каждому ставится отметка выдачи (REQ-EVT-004).

## Что видит пользователь

Модалку «Приёмы пищи ДД.ММ: позиция»: поле «по одному названию в строке», подсказка и «Сохранить».

## Действия и куда они ведут

- «Сохранить» → «Приёмы пищи смены ДД.ММ сохранены», возврат на [карточку позиции](event_detail.md).

## Бизнес-правила

- Правят менеджер и тимлид позиции (штаб и волонтёр — 403); на завершённой позиции — 403.
- Не больше 8 слотов, названия до 40 символов, без повторов; пусто — один «Обед» по умолчанию.
- Убранный слот удаляется вместе с выдачами; переименование = удаление + создание; смена порядка выдачи сохраняет.

## UX: известные проблемы и идеи

- Нет переименования с сохранением выдач.
