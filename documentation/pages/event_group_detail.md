# /events/groups/<int:group_id>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_detail` → `/events/groups/<int:group_id>/` |
| Вьюха | `blog.views.events.event_group_detail` (`blog/views/events.py:135`) |
| Шаблоны | `blog/position_list.html`<br>`blog/partials/_sheet_help.html`<br>`blog/partials/_volunteer_wishes_table.html`<br>`blog/partials/_event_group_hq.html` |
| Доступ | `login_required`, `can_manage_wishes`, `can_process_applications`, `has_manager_access`, `is_team_lead_in_event_group` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [confirm](../components/ui/confirm.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `application_shift_decisions_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`can_manage_wishes` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`event_staff_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`functions_overview` ([services.event_functions](../components/py/services.event_functions.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`is_team_lead_in_event_group` ([services.roles](../components/py/services.roles.md))<br>`wishes_for_event_group` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md), [`event_list`](event_list.md), [`event_sheet`](event_sheet.md), [`legacy_migration_group`](legacy_migration_group.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | [`application_create`](application_create.md), [`event_create`](event_create.md), [`event_detail`](event_detail.md), `event_group_delete`, [`event_group_edit`](event_group_edit.md), `event_group_hq_add`, `event_group_hq_remove`, `event_group_open_recruitment`, `event_group_roster_export`, [`event_list`](event_list.md), [`event_sheet`](event_sheet.md), [`event_sheet_link`](event_sheet_link.md), [`profile_detail`](profile_detail.md), [`shift_chat_link`](shift_chat_link.md), [`volunteer_wish_add`](volunteer_wish_add.md), `volunteer_wish_delete`, [`volunteer_wish_edit`](volunteer_wish_edit.md), `volunteer_wish_take`, [`volunteer_wish_take_shift`](volunteer_wish_take_shift.md), `volunteer_wish_untake`, [`volunteer_wishes`](volunteer_wishes.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
