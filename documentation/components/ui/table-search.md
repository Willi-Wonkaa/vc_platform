# Поиск по таблице

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | поиск по строкам таблицы (все слова, ё/е, без регистра) |
| Поведение | `blog/static/blog/js/tables.js::initTableFilter` |
| Признак в шаблоне | `data-table-filter\b|_table_search\.html` |

**Где используется** (13):

- `blog/event_group_roster.html`
- `blog/event_list.html`
- `blog/partials/_settings_categories.html`
- `blog/partials/_settings_hard_ban.html`
- `blog/partials/_settings_locations.html`
- `blog/partials/_settings_organizations.html`
- `blog/partials/_settings_organizers.html`
- `blog/partials/_settings_perks.html`
- `blog/partials/_table_search.html`
- `blog/pending_applications.html`
- `blog/position_list.html`
- `blog/user_list.html`
- `blog/volunteer_wishes.html`
<!-- generated:end -->

## Что это и как выглядит

Поле поиска над таблицей: фильтрует строки по всем словам запроса в любом порядке,
без регистра, ё/е, `@` и лишних пробелов; debounce 200 мс; при нуле совпадений —
строка-статус.

## Как подключить (разметка)

Готовый партиал: `{% include 'blog/partials/_table_search.html' %}` или поле
`<input data-table-filter="#table-id">`. Строки ищутся по `data-search` (или тексту).

- `[data-table-role-filter="#id"]` — дополнительный фильтр по `data-role` строки.
- `[data-table-query-form="#id"]` — передать `q`/`role` серверу (для больших списков).

## Когда НЕ использовать

- Когда строк больше, чем подгружено, ищи на сервере (`services/user_table.py`), а не по DOM.

## Подводные камни

- После изменения строк из JS отправь событие `table:rowschanged` — поиск применится заново.
