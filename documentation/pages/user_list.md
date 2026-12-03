# Пользователи

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `user_list` → `/users/` |
| Вьюха | `blog.views.volunteers.user_list` (`blog/views/volunteers.py:134`) |
| Шаблоны | `blog/user_list.html`<br>`blog/partials/_table_search.html`<br>`blog/partials/_user_list_rows.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [infinite-scroll](../components/ui/infinite-scroll.md), [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md) |
| Сервисы и данные | `table_payload` ([services.react_user_table](../components/py/services.react_user_table.md))<br>`user_table_context` ([services.user_table](../components/py/services.user_table.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Пользователи» |
| Откуда ведут ссылки | — |
| Куда ведёт | [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

Реестр всех пользователей для менеджера: найти волонтёра, посмотреть роль, контакты, часы и активность.

## Что видит пользователь

«Пользователи», поиск, фильтр по роли, таблица: «Фамилия», «Имя», «Отчество», «Возраст», «Роль», «Telegram», «Способ связи», «Посл.» (последняя активность), «Часов», «Мероприятия». Кнопки «Показать ещё» (следующая страница) и «Подгрузить всё».

## Действия и куда они ведут

- Строка → [профиль](profile_detail.md) (не проверено, вся ли строка кликабельна).
- «Показать ещё» / поиск → AJAX-подгрузка строк.
- «Подгрузить всё» → полная таблица (`all=1`), браузер кэширует её и перепроверяет по ETag.

## Бизнес-правила

- Только менеджер/техадмин.
- Полная таблица привязана к владельцу (`table_owner`); чужой владелец — 403.
- Кэш приватный, с обязательной перепроверкой: права и данные проверяются при каждом заходе.

## UX: известные проблемы и идеи

- Нет.
