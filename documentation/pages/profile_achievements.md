# /profile/<int:user_id>/achievements/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_achievements` → `/profile/<int:user_id>/achievements/` |
| Вьюха | `blog.views.profiles.profile_achievements` (`blog/views/profiles.py:297`) |
| Шаблоны | `blog/profile_achievements.html`<br>`blog/partials/_appearance_icon.html` |
| Доступ | `login_required`, `has_extended_access_to_profile` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `build_profile_achievements` ([services.achievements](../components/py/services.achievements.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Достижения» |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
