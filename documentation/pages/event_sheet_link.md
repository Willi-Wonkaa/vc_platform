# /events/groups/<int:group_id>/sheet/link/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_sheet_link` → `/events/groups/<int:group_id>/sheet/link/` |
| Вьюха | `blog.views.event_sheets.event_sheet_link` (`blog/views/event_sheets.py:20`) |
| Шаблоны | `blog/event_sheet_import.html`<br>`blog/partials/_event_sheet_import.html`<br>`blog/partials/_sheet_help.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `apply_prepared_sheet` ([services.event_sheets](../components/py/services.event_sheets.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`event_sheet`](event_sheet.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
