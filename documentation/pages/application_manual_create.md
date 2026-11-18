# /applications/manual-create/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_manual_create` → `/applications/manual-create/` |
| Вьюха | `blog.views.applications.application_manual_create` (`blog/views/applications.py:135`) |
| Шаблоны | `blog/application_manual_form.html`<br>`blog/partials/_application_manual_form_body.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal-form](../components/ui/modal-form.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `create_manual_application` ([services.applications](../components/py/services.applications.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`get_event_by_id` ([data_controller.events](../components/py/data_controller.events.md))<br>`users_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md), [`pending_applications`](pending_applications.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
