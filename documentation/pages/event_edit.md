# /events/<int:event_id>/edit/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_edit` → `/events/<int:event_id>/edit/` |
| Вьюха | `blog.views.events.event_edit` (`blog/views/events.py:566`) |
| Шаблоны | `blog/event_form.html`<br>`blog/partials/_event_form_body.html`<br>`blog/partials/_role_plan_editor.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [datepicker](../components/ui/datepicker.md), [modal-form](../components/ui/modal-form.md), [shift-chips](../components/ui/shift-chips.md), [timepicker](../components/ui/timepicker.md) |
| Сервисы и данные | `send_pending_approval_links` ([services.notifications](../components/py/services.notifications.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Назначить персонал» |
| Откуда ведут ссылки | [`event_detail`](event_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
