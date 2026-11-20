# Выбор людей из всей базы

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | выбрать **людей** (поиск по всей базе на сервере) |
| Поведение | `blog/static/blog/js/selects.js::initRemoteSelect` |
| Признак в шаблоне | `data-select-remote\b` |

**Где используется** (10):

- `blog/account_merge_admin.html`
- `blog/analytics_journeys.html`
- `blog/partials/_application_manual_form_body.html`
- `blog/partials/_event_group_hq.html`
- `blog/partials/_role_section.html`
- `blog/partials/_settings_requirements.html`
- `blog/partials/_settings_team_leaders.html`
- `blog/partials/_volunteer_wish_form.html`
- `blog/tech_notifications.html`
- `blog/tech_special.html`
<!-- generated:end -->

## Что это и как выглядит

Выбор людей из **всей базы**: чипы выбранных + окно с поиском. Без запроса подгружает первые
`users_picker_limit` человек; ввод (debounce 200 мс) уходит на сервер
`/users/picker-data/?q=…&filter=…` (`VC_URLS.usersPickerData`). Пока ответ не пришёл,
видны локальные совпадения и «Поиск по всей базе…»; устаревшие ответы отбрасываются.

## Как подключить (разметка)

```django
<div class="category-chips" data-chip-select data-select-remote="users"
     data-field-name="{{ action }}-users" data-empty-text="Никто не выбран"
     data-filter="{{ picker_filter }}">
  <div class="cat-chips-search">
    <input type="text" placeholder="Начните вводить имя или фамилию…" data-chips-search readonly>
  </div>
  <div class="cat-chips-row" data-chips-selected></div>
</div>
```

- `data-field-name` — имя скрытых `<input>`, которые уйдут в форму (по одному на человека).
- `data-filter` — фильтр ролей, применяется на сервере **до** лимита.
- `data-preselect` — заранее выбранные.
- `data-chip-single` — выбрать одного.

Поиск и фильтр на сервере — `blog/services/user_table.py::search_users`.

## Когда НЕ использовать

- Выбор из справочника (категории, плюшки, локации) — [chip-select](chip-select.md).

## Подводные камни

- Никогда не отбирай людей по подгруженной порции на клиенте — человек вне неё не найдётся.
- Пример переиспользования — партиал `blog/partials/_role_section.html`.
