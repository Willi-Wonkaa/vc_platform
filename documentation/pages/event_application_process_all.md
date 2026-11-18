# Принять все заявки позиции

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_application_process_all` → `/events/<int:event_id>/applications/process-all/` |
| Вьюха | `blog.views.applications.application_process_all` (`blog/views/applications.py:388`) |
| Шаблоны | `blog/application_process_all_confirm.html` |
| Доступ | `login_required`, `require_POST`, `can_process_applications`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ⛔ |
| Компоненты | — |
| Сервисы и данные | `can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`process_application` ([services.applications](../components/py/services.applications.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

«Принять всех» на [карточке позиции](event_detail.md): одобрить все новые заявки позиции, с
предупреждением о перенаборе.

## Что видит пользователь

При перенаборе — страница «Принять все заявки?» с названием позиции и расчётом: сколько
наберётся, сколько нужно, превышение в людях и процентах; кнопки «Да, принять всех» и «Нет,
вернуться к заявкам». Без перенабора — сразу результат.

## Действия и куда они ведут

- «Да, принять всех» / без перенабора → «Принято заявок: N.», возврат на
  [карточку позиции](event_detail.md) к `#applications`.
- Нет новых заявок → «Необработанных заявок нет.»

## Бизнес-правила

- Право — `can_process_applications` (тимлид позиции или менеджер); иначе 403.
- Завершённая позиция — 403 «Мероприятие завершено — заявки менять больше нельзя.»
- Перенабор: (одобренные заявки + новые) > сумма `volunteer_needed` смен.

## UX: известные проблемы и идеи

- Перенабор сравнивает число **заявок** с числом **мест на сменах**: заявка на несколько смен
  считается за одну, поэтому расчёт может расходиться с набором по сменам. ⚠ баг?
- GET без перенабора тоже одобряет все заявки (нет `require_POST`). ⚠ баг?
