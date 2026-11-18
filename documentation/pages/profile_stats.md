# /profile/<int:user_id>/stats/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_stats` → `/profile/<int:user_id>/stats/` |
| Вьюха | `blog.views.profiles.profile_stats` (`blog/views/profiles.py:322`) |
| Шаблоны | `blog/profile_stats.html`<br>`blog/partials/_appearance_icon.html`<br>`blog/partials/_stat_card.html` |
| Доступ | `login_required`, `has_extended_access_to_profile` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `build_period_stats` ([services.stats_cards](../components/py/services.stats_cards.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Статистика» |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
