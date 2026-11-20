# `services.event_day_dashboard`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/event_day_dashboard.py`

> REQ-EVT-006 «Дашборд дня» и REQ-EVT-007 «Общий список» мероприятия.

| Публичное имя | Строка | Описание |
|---|---|---|
| `can_view_group_dashboard(user, group, day)` | 22 | Менеджер/техадмин, тимлиды (в т.ч. временные) позиций мероприятия, штаб сегодня или в day. |
| `can_see_roster_phones(user, group)` | 33 | Телефоны в общем списке: менеджер/техадмин, штаб, постоянные тимлиды функций мероприятия. |
| `day_dashboard(group, day)` | 82 | {'functions': [строка на позицию со сменами в day], 'total': итог по людям}. |
| `chart_payload(dashboard)` | 127 | Данные для `json_script` графика: только примитивы. |
| `group_days(group)` | 133 |  |
| `group_roster(group)` | 137 | {'days': [дни смен], 'rows': [{'user', 'age', 'cells': [{'day', 'entries': [{label, shift, arrived, ate, meals_total, meals}]}]}]}. |
<!-- generated:end -->

## Когда использовать

Сводка мероприятия по дню (ожидается / пришли / поели по функциям) и таблица «человек × дни». Права
просмотра — `can_view_group_dashboard`, телефоны — `can_see_roster_phones`.

## Заметки

Источники и определения «пришёл» — те же, что у `position_stats` (REQ-EVT-005). Число запросов
фиксировано (7 — день, 8 — список) и не зависит от числа людей/смен.
