# /profile/<int:user_id>/comment/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_comment_add` → `/profile/<int:user_id>/comment/` |
| Вьюха | `blog.views.profiles.profile_comment_add` (`blog/views/profiles.py:568`) |
| Шаблоны | `blog/profile_comment_form.html` |
| Доступ | `login_required`, `has_extended_access_to_profile`, `has_manager_access`, `is_team_leader` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`is_team_leader` ([services.roles](../components/py/services.roles.md)) |
| Пути CJM | [CJM — Тим-лидер](../journeys/team-leader-web.html) — «Комментарий» |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
