# /applications/new/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_create` → `/applications/new/` |
| Вьюха | `blog.views.applications.application_create` (`blog/views/applications.py:26`) |
| Шаблоны | `blog/application_form.html`<br>`blog/partials/_application_form_body.html` |
| Доступ | `login_required` |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal](../components/ui/modal.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `account_is_complete` ([services.roles](../components/py/services.roles.md))<br>`account_missing_fields` ([services.roles](../components/py/services.roles.md))<br>`applications_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`check_application_requirements` ([services.requirements](../components/py/services.requirements.md))<br>`get_event_by_id` ([data_controller.events](../components/py/data_controller.events.md))<br>`notify_application_submitted` ([services.notifications](../components/py/services.notifications.md))<br>`recalc_user_achievements` ([services.achievements](../components/py/services.achievements.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Заявки с сайта/бота»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Форма заявки» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`public_event_detail`](public_event_detail.md) |
| Куда ведёт | [`application_cancel`](application_cancel.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
