# Принять все заявки

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_process_all` → `/applications/process-all/` |
| Вьюха | `blog.views.applications.application_process_all` (`blog/views/applications.py:388`) |
| Шаблоны | `blog/application_process_all_confirm.html` |
| Доступ | `login_required`, `require_POST`, `can_process_applications`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ↪ · Техадмин ↪ |
| Компоненты | — |
| Сервисы и данные | `can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`process_application` ([services.applications](../components/py/services.applications.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Все / необработанные» |
| Откуда ведут ссылки | [`pending_applications`](pending_applications.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Подтверждение массового «Принять всех», когда это даёт перенабор. Глобальный вариант — для
всех новых заявок системы (из [очереди](pending_applications.md)).

## Что видит пользователь

Страница появляется только при перенаборе: «Принять все заявки?», число необработанных заявок,
сколько наберётся и сколько было нужно, на сколько человек и на сколько процентов больше
плана; кнопки «Да, принять всех» и «Нет, вернуться к заявкам». Без перенабора заявки
принимаются сразу.

## Действия и куда они ведут

- «Да, принять всех» → все заявки `new` одобряются, «Принято заявок: N.», возврат в
  [очередь](pending_applications.md).
- Нет новых заявок → «Необработанных заявок нет.»

## Бизнес-правила

- Глобальный вариант — только менеджер/техадмин, иначе 403.
- Перенабор считается только для варианта с позицией ([event_application_process_all](event_application_process_all.md));
  в глобальном `needed` не задан, поэтому подтверждения не бывает — принимается сразу.
- Каждая заявка проходит `process_application(..., 'approved')` — со всеми оповещениями.

## UX: известные проблемы и идеи

- Вьюха не ограничена POST: GET-запрос без перенабора сразу одобряет все заявки. ⚠ баг?
