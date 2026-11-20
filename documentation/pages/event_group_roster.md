# /events/groups/<int:group_id>/roster/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_roster` → `/events/groups/<int:group_id>/roster/` |
| Вьюха | `blog.views.event_dashboard.event_group_roster` (`blog/views/event_dashboard.py:33`) |
| Шаблоны | `blog/event_group_roster.html` |
| Доступ | `login_required`, `can_see_roster_phones`, `can_view_group_dashboard` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md) |
| Сервисы и данные | `can_see_roster_phones` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md))<br>`can_view_group_dashboard` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`group_roster` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_dashboard`](event_group_dashboard.md), [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`event_group_dashboard`](event_group_dashboard.md), [`event_group_detail`](event_group_detail.md) |
<!-- generated:end -->

## Зачем страница

Общий список волонтёров мероприятия по дням (REQ-EVT-007): кто, в какой день, на какой функции и
смене, пришёл ли и поел ли.

## Что видит пользователь

- Ссылка на мероприятие, «Общий список», число людей; кнопка «Дашборд дня».
- Поиск (`data-table-filter`) по ФИО, Telegram, функциям (и телефону, если виден); легенда значков.
- Таблица (`data-sortable`, `data-hideable-columns`, `.wide-table` в `.table-scroll`): «Фамилия»,
  «Имя», «Возраст», «Телефон» (не всем), «Telegram» (`@ник` ссылкой), затем колонка на каждый
  день смен (сегодня подсвечен). В ячейке — каждая одобренная смена дня строкой: ✓/○ чек-ин,
  функция (ссылка на позицию), время смены, «🍽 n/m» (подсказка — по приёмам пищи); нет смены — «—».

## Действия и куда они ведут

- Функция в ячейке → [карточка позиции](event_detail.md); «Дашборд дня» → [дашборд](event_group_dashboard.md).

## Бизнес-правила

- Строка — человек хотя бы с одной одобренной сменой мероприятия (отменённые заявки не считаются).
- Чек-ин — участие `attended` или вход по QR; приёмы пищи — выдачи по слотам смены.
- Доступ — как у дашборда дня. Телефон — менеджер/техадмин, штаб, постоянные тимлиды функций
  мероприятия (они уже видят телефоны в таблице набора); временному тимлиду — без колонки.
- Расчёт — `services/event_day_dashboard.py::group_roster`, 8 запросов на мероприятие.

## UX: известные проблемы и идеи

- Нет выгрузки в Excel именно этой таблицы — есть «Скачать Excel участников» на странице мероприятия.
