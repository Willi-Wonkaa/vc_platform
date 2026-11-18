# /events/<int:event_id>/close/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_close` → `/events/<int:event_id>/close/` |
| Вьюха | `blog.views.events.event_close` (`blog/views/events.py:773`) |
| Шаблоны | `blog/event_close.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `event_closing_checklist` ([services.applications](../components/py/services.applications.md))<br>`get_user_by_id` ([data_controller.users](../components/py/data_controller.users.md))<br>`grant_event_participants` ([services.achievements](../components/py/services.achievements.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`recalc_user_achievements` ([services.achievements](../components/py/services.achievements.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Завершено»<br>[CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Завершение блокируется»<br>[CJM — Менеджер](../journeys/manager-web.html) — «Завершить»<br>[CJM — Тим-лидер](../journeys/team-leader-web.html) — «Меро завершено менеджером» |
| Откуда ведут ссылки | [`event_detail`](event_detail.md) |
| Куда ведёт | [`event_detail`](event_detail.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
