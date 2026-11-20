# /events/groups/<int:group_id>/dashboard/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_dashboard` → `/events/groups/<int:group_id>/dashboard/` |
| Вьюха | `blog.views.event_dashboard.event_group_dashboard` (`blog/views/event_dashboard.py:17`) |
| Шаблоны | `blog/event_group_dashboard.html`<br>`blog/partials/_donut.html` |
| Доступ | `login_required`, `can_view_group_dashboard` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [datepicker](../components/ui/datepicker.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `can_view_group_dashboard` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md))<br>`chart_payload` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md))<br>`day_dashboard` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`group_days` ([services.event_day_dashboard](../components/py/services.event_day_dashboard.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`event_group_roster`](event_group_roster.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`event_group_roster`](event_group_roster.md) |
<!-- generated:end -->

## Зачем страница

Утренняя картина дня для штаба (REQ-EVT-006): по каждой функции, у которой в выбранный день есть
смены, — сколько людей ожидается, сколько пришло (чек-ин), сколько поело и сколько осталось покормить.

## Что видит пользователь

- Ссылка на мероприятие, заголовок «Дашборд дня» с датой; кнопка «Общий список».
- Выбор дня: календарь (`data-datepicker`, GET `day`, по умолчанию сегодня), быстрые «Вчера /
  Сегодня / Завтра» и пилюли с днями смен мероприятия.
- Плитки: «Ожидается», «Пришли», «Поели», «Осталось покормить» — по разным людям за день.
- «Итоги дня»: кольца «Пришли из ожидаемых» и «Поели из пришедших» (SVG, `partials/_donut.html`).
- «По функциям»: chip-select функций (все выбраны) и сгруппированные столбики
  (`day-dashboard.js`, `initDayBars`): блок на функцию, «ожидается» — синий, «пришли» — зелёный,
  «поели» — оранжевый; число над столбиком, подпись функции снизу, подсказка при наведении/фокусе
  (у «поели» — разбивка по приёмам пищи). Снятие функции перерисовывает график без перезагрузки.
- Свёрнутая «Таблицей» — те же числа строками со ссылками на позиции.
- Нет смен в день — сообщение «В этот день у мероприятия нет смен».

## Действия и куда они ведут

- «Показать» / пилюли дней → эта же страница с `?day=`.
- Название функции в таблице → [карточка позиции](event_detail.md).
- «Общий список» → [общий список](event_group_roster.md); ссылка мероприятия → [мероприятие](event_group_detail.md).

## Бизнес-правила

- Ожидается — одобренные решения по сменам дня (отменённые заявки не считаются); пришли — участие
  `attended` или вход в `ShiftAttendance`; поели — хотя бы один приём пищи смены дня; осталось
  покормить — пришли, но не ели.
- Доступ: менеджер/техадмин, тимлиды и временные тимлиды позиций мероприятия, штаб сегодня или
  выбранного дня; остальным 403. Расчёт — `services/event_day_dashboard.py`, 7 запросов на день.

## UX: известные проблемы и идеи

- При десятках функций график прокручивается горизонтально; выбор функций помогает сузить.
