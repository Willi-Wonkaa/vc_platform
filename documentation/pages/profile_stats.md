# Статистика по периодам

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_stats` → `/profile/<int:user_id>/stats/` |
| Вьюха | `blog.views.profiles.profile_stats` (`blog/views/profiles.py:329`) |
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

Итоги волонтёра по периодам в виде карточек, которыми удобно поделиться (скриншот в канал).

## Что видит пользователь

«Моя статистика» (или «Статистика: <ФИО>»), подпись «Итоги по периодам — можно поделиться»,
«← В профиль». Блок «Текущий сезон» (если есть) и «По месяцам». В карточке: часы, мероприятия,
«людям помог», категории, организации, любимая категория, самая быстрая заявка после поста.
Месяц без участий приглушён — «Без активности».

## Действия и куда они ведут

- «← В профиль» → [профиль](profile_detail.md). Других действий нет.

## Бизнес-правила

- Доступ как к достижениям: владелец или расширенный доступ, иначе 403.
- Сезон — сезон ПГАС; данные собирает `build_period_stats`.

## UX: известные проблемы и идеи

- Кнопки «поделиться» нет — делиться предлагается скриншотом.
