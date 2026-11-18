# /events/groups/<int:group_id>/sheet/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_sheet` → `/events/groups/<int:group_id>/sheet/` |
| Вьюха | `blog.views.event_sheets.event_sheet` (`blog/views/event_sheets.py:8`) |
| Шаблоны | `blog/event_sheet.html`<br>`blog/partials/_sheet_help.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`event_sheet_links_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`google_sheets_connection` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`sheet_leaders_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`zone_responsibles_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | [`event_group_detail`](event_group_detail.md), `event_sheet_export`, [`event_sheet_link`](event_sheet_link.md), `event_sheet_sync`, [`google_sheets_settings`](google_sheets_settings.md), [`profile_detail`](profile_detail.md), [`sheet_team_leader_bind`](sheet_team_leader_bind.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
