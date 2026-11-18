# Необработанные заявки

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `pending_applications` → `/applications/pending/` |
| Вьюха | `blog.views.applications.pending_applications` (`blog/views/applications.py:561`) |
| Шаблоны | `blog/pending_applications.html`<br>`blog/partials/_appearance_icon.html`<br>`blog/partials/_table_search.html`<br>`blog/partials/_pool_table.html`<br>`blog/partials/_pool_position_pick.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md) |
| Сервисы и данные | `applications_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`pending_overview` ([services.application_pool](../components/py/services.application_pool.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Заявки и участники»<br>[CJM — Тим-лидер](../journeys/team-leader-web.html) — «Заявки на рассмотрении» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`import_preview`](import_preview.md) |
| Куда ведёт | [`application_manual_create`](application_manual_create.md), `application_process`, [`application_process_all`](application_process_all.md), [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`event_group_pool`](event_group_pool.md), [`import_preview`](import_preview.md), `pool_return`, `pool_take`, [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

Общая очередь необработанных заявок по всем позициям — разобрать новые заявки в одном месте.

## Что видит пользователь

Заголовок «Заявки», кнопки «Добавить заявки волонтёров» (модалка), «Импорт», «Принять всех»
(если есть новые), поиск и таблицу: «Мероприятие», «ФИО», «Telegram», «Телефон» и кнопки
«Принять» / «Отклонить» в строке. Строка ведёт на набор позиции.

Ниже — раздел «Заявки на мероприятия» (REQ-APP-005): заявки из пула, по таблице на мероприятие
(только где есть незабранные дни), с кнопками «Забрать» / «Вернуть» и ссылкой «Пул: фильтры по дням».

## Действия и куда они ведут

- Строка → [карточка позиции](event_detail.md) к якорю `#applications`.
- «Принять» / «Отклонить» → `application_process` (решение по всей заявке).
- «Принять всех» → [принять все заявки](application_process_all.md).
- «Забрать» / «Вернуть» в разделе пула → `pool_take` / `pool_return` (POST), возврат сюда;
  «Пул: фильтры по дням» → [пул мероприятия](event_group_pool.md).
- «Добавить заявки волонтёров» → [ручное добавление](application_manual_create.md);
  «Импорт» → [импорт заявок](import_preview.md).

## Бизнес-правила

- В очереди — заявки в статусе `new`, старые сверху.
- Доступ по измерению — только менеджер и техадмин; тимлиду очередь недоступна, он разбирает
  заявки на [карточке позиции](event_detail.md).
- Оповещения волонтёру о решении — см. [каталог оповещений](../notifications.md).

## UX: известные проблемы и идеи

- Здесь решение принимается на всю заявку, а на карточке позиции — по каждой смене; два разных
  способа решать одно и то же.
