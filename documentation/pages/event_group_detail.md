# Мероприятие: функции и позиции

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_detail` → `/events/groups/<int:group_id>/` |
| Вьюха | `blog.views.events.event_group_detail` (`blog/views/events.py:135`) |
| Шаблоны | `blog/position_list.html`<br>`blog/partials/_sheet_help.html`<br>`blog/partials/_volunteer_wishes_table.html`<br>`blog/partials/_pool_table.html`<br>`blog/partials/_event_group_hq.html`<br>`blog/partials/_pool_position_pick.html` |
| Доступ | `login_required`, `can_manage_wishes`, `can_process_applications`, `can_view_group_dashboard`, `can_view_pool`, `has_manager_access`, `is_team_lead_in_event_group` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [confirm](../components/ui/confirm.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `application_shift_decisions_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`can_manage_wishes` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`can_view_group_dashboard` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md))<br>`can_view_pool` ([services.application_pool](../components/py/services.application_pool.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`event_staff_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`functions_overview` ([services.event_functions](../components/py/services.event_functions.md))<br>`group_has_open_recruitment` ([services.event_recruitment](../components/py/services.event_recruitment.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`is_team_lead_in_event_group` ([services.roles](../components/py/services.roles.md))<br>`my_request` ([services.application_pool](../components/py/services.application_pool.md))<br>`open_days` ([services.application_pool](../components/py/services.application_pool.md))<br>`pool_rows` ([services.application_pool](../components/py/services.application_pool.md))<br>`viewer_positions` ([services.application_pool](../components/py/services.application_pool.md))<br>`wishes_for_event_group` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md), [`event_group_close`](event_group_close.md), [`event_group_dashboard`](event_group_dashboard.md), [`event_group_pool`](event_group_pool.md), [`event_group_roster`](event_group_roster.md), [`event_list`](event_list.md), [`event_sheet`](event_sheet.md), [`legacy_migration_group`](legacy_migration_group.md), [`pending_applications`](pending_applications.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | [`application_create`](application_create.md), [`event_create`](event_create.md), [`event_detail`](event_detail.md), [`event_group_close`](event_group_close.md), `event_group_close_recruitment`, [`event_group_dashboard`](event_group_dashboard.md), `event_group_delete`, [`event_group_edit`](event_group_edit.md), `event_group_hq_add`, `event_group_hq_remove`, `event_group_open_recruitment`, [`event_group_pool`](event_group_pool.md), [`event_group_roster`](event_group_roster.md), `event_group_roster_export`, [`event_list`](event_list.md), [`event_sheet`](event_sheet.md), [`event_sheet_link`](event_sheet_link.md), [`pool_request_create`](pool_request_create.md), `pool_return`, `pool_take`, [`profile_detail`](profile_detail.md), [`shift_chat_link`](shift_chat_link.md), [`volunteer_wish_add`](volunteer_wish_add.md), `volunteer_wish_delete`, [`volunteer_wish_edit`](volunteer_wish_edit.md), `volunteer_wish_take`, [`volunteer_wish_take_shift`](volunteer_wish_take_shift.md), `volunteer_wish_untake`, [`volunteer_wishes`](volunteer_wishes.md) |
<!-- generated:end -->

## Зачем страница

Страница мероприятия (`EventGroup`): его функции и позиции со сменами; для менеджера и тимлидов
— сводка набора, заявок, Добро.ру, желающие и штаб.

## Что видит пользователь

- Ссылка «Мероприятия», название, «Функции»; ссылка на Google-таблицу, если привязана.
- Кнопка «Подать заявку» (модалка).
- Галочка «Скрыть прошедшие» (волонтёру включена по умолчанию, менеджеру и тимлиду — выключена).
- Таблица функций и позиций с поиском. Волонтёр видит: ID, локацию, дату, статус, набор.
  **Менеджер и тимлиды функций мероприятия** видят расширенную таблицу: функция, тим-лидер(ы),
  ответственный менеджер, смены с набором и обработкой заявок, чат смены, Добро.ру (У —
  уникальная, О — общая с индексом, «-» — нет ссылки).
- **Менеджер:** «Скачать Excel участников», связь с Google-таблицей, «Редактировать мероприятие»,
  блок «Штаб по дням»; «Открыть набор на всё мероприятие» — или, если на будущих сменах набор уже
  открыт, «Закрыть набор на всё мероприятие» (REQ-EVT-002); «Закрыть всё мероприятие», пока есть
  незавершённые позиции (REQ-EVT-003).
- **Менеджер, техадмин, тимлиды и временные тимлиды позиций мероприятия, штаб сегодняшнего дня:**
  кнопки «Дашборд дня» (REQ-EVT-006) и «Общий список» (REQ-EVT-007). Волонтёру их нет.
- **Кто может управлять пожеланиями:** блок «🙋 Желающие» с кнопками «Показать забранных»,
  «+ Добавить», «Вся табличка».
- **Менеджер, тимлиды и временные тимлиды мероприятия:** под желающими — карточка «📝 Заявки»
  (REQ-APP-005): заявки на мероприятие из пула (бот и сайт) той же таблицей, что на странице пула,
  с «Забрать» / «Вернуть».

## Действия и куда они ведут

- Строка позиции → [карточка позиции](event_detail.md).
- «Подать заявку» → [подача заявки](application_create.md).
- «Редактировать мероприятие» → [правка мероприятия](event_group_edit.md); «+ Функция» →
  [новая функция](event_function_create.md).
- Google-таблица → [связь с таблицей](event_sheet_link.md).
- Чат смены → [ссылка на чат](shift_chat_link.md) (менеджер и тимлид этой функции).
- «Закрыть набор на всё мероприятие» → `event_group_close_recruitment` (POST), возврат сюда.
- «Закрыть всё мероприятие» → [экран закрытия](event_group_close.md).
- «Вся табличка» → [пожелания волонтёров](volunteer_wishes.md).
- «Дашборд дня» → [дашборд дня](event_group_dashboard.md); «Общий список» →
  [общий список волонтёров](event_group_roster.md).
- «Забрать» / «Вернуть» в карточке «📝 Заявки» → `pool_take` / `pool_return` (POST), возврат к
  карточке; «Пул: фильтры по дням» → [пул мероприятия](event_group_pool.md).

## Бизнес-правила

- Сортировка: ближайшие предстоящие и идущие → прошедшие → позиции без смен.
- Набор смены: одобрено/нужно; при `volunteer_needed = 0` и одобренных — условный перенабор
  (100% + 100% за каждого).
- Отменённые заявки в счётчиках не участвуют.
- Штаб по дням назначает менеджер.

## UX: известные проблемы и идеи

- Позиции не фильтруются по публикации — волонтёр видит и неопубликованные. ⚠ баг?
- Вид «менеджера» включается и для тимлида любой функции мероприятия, но кнопки управления —
  только у менеджера.
