# /events/new/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_create` → `/events/new/` |
| Вьюха | `blog.views.events.event_create` (`blog/views/events.py:539`) |
| Шаблоны | `blog/event_form.html`<br>`blog/partials/_event_form_body.html`<br>`blog/partials/_role_plan_editor.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [datepicker](../components/ui/datepicker.md), [modal-form](../components/ui/modal-form.md), [shift-chips](../components/ui/shift-chips.md), [timepicker](../components/ui/timepicker.md) |
| Сервисы и данные | `event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Черновик»<br>[CJM — Менеджер](../journeys/manager-web.html) — «Создать меро» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_group_detail`](event_group_detail.md), [`import_preview`](import_preview.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
