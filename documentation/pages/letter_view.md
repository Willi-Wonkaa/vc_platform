# /profile/<int:user_id>/letters/<int:event_id>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `letter_view` → `/profile/<int:user_id>/letters/<int:event_id>/` |
| Вьюха | `blog.views.profiles.letter_view` (`blog/views/profiles.py:341`) |
| Шаблоны | `blog/letter.html` |
| Доступ | `login_required`, `has_extended_access_to_profile`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ⛔ |
| Компоненты | — |
| Сервисы и данные | `events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`letter_context` ([services.letter_render](../components/py/services.letter_render.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`render_letter_pdf` ([services.letter_render](../components/py/services.letter_render.md))<br>`render_letter_png` ([services.letter_render](../components/py/services.letter_render.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Благодарности» |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
