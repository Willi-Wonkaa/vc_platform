# Комментарий к волонтёру

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_comment_add` → `/profile/<int:user_id>/comment/` |
| Вьюха | `blog.views.profiles.profile_comment_add` (`blog/views/profiles.py:571`) |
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

Оставить внутренний комментарий о волонтёре (поведение на смене, особенности) — для других
организаторов.

## Что видит пользователь

Модалку «Комментарий: ФИО» с полями текст и мероприятие; кнопка «Добавить комментарий».

## Действия и куда они ведут

- «Добавить комментарий» → «Комментарий добавлен.», возврат в [профиль](profile_detail.md).

## Бизнес-правила

- Менеджер — о ком угодно и с привязкой к любой позиции.
- Тимлид — только при расширенном доступе к профилю, не о себе, и только с привязкой к своим
  незавершённым позициям.
- Волонтёр комментарии о себе не видит никогда.

## UX: известные проблемы и идеи

- Удаления и правки комментария на сайте нет (не проверено).
