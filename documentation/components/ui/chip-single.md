# Выбор одного значения чипами

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | выбрать **одно** значение из короткого списка чипами |
| Поведение | `blog/static/blog/js/selects.js` |
| Признак в шаблоне | `data-chip-single\b` |

**Где используется** (8):

- `blog/account_merge_admin.html`
- `blog/analytics_dashboard.html`
- `blog/partials/_event_form_body.html`
- `blog/partials/_event_group_hq.html`
- `blog/partials/_settings_requirements.html`
- `blog/partials/_settings_team_leaders.html`
- `blog/partials/_volunteer_wish_form.html`
- `blog/tech_special.html`
<!-- generated:end -->

## Что это и как выглядит

Режим [chip-select](chip-select.md) для выбора **одного** значения: выбранное — один чип,
новый выбор заменяет старый.

## Как подключить (разметка)

Как chip-select плюс атрибут `data-chip-single`. Чаще всего вместе с `data-select-remote="users"`
(выбор одного человека, например при слиянии аккаунтов):

```django
<div class="category-chips" data-chip-select data-chip-single data-select-remote="users"
     data-field-name="first" data-empty-text="Не выбран"> … </div>
```

## Когда НЕ использовать

- Короткий список значений без поиска — обычный `<select>` проще и доступнее.

## Подводные камни

- Поведение и разметка общие с chip-select — правь там, отдельной реализации нет.
