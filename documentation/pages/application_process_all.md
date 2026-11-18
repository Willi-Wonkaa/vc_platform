# /applications/process-all/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_process_all` → `/applications/process-all/` |
| Вьюха | `blog.views.applications.application_process_all` (`blog/views/applications.py:387`) |
| Шаблоны | `blog/application_process_all_confirm.html` |
| Доступ | `login_required`, `can_process_applications`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ↪ · Техадмин ↪ |
| Компоненты | — |
| Сервисы и данные | `can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`process_application` ([services.applications](../components/py/services.applications.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Все / необработанные» |
| Откуда ведут ссылки | [`pending_applications`](pending_applications.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
