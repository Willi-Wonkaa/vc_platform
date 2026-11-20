# Выбор нескольких значений (чипы)

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | выбрать **несколько** значений из известного списка |
| Поведение | `blog/static/blog/js/selects.js::initChipSelects` |
| Признак в шаблоне | `data-chip-select\b` |

**Где используется** (21):

- `blog/account_merge_admin.html`
- `blog/analytics_journeys.html`
- `blog/event_group_dashboard.html`
- `blog/event_group_pool.html`
- `blog/legacy_migration_base.html`
- `blog/partials/_application_form_body.html`
- `blog/partials/_application_manual_form_body.html`
- `blog/partials/_event_form_body.html`
- `blog/partials/_event_group_form.html`
- `blog/partials/_event_group_hq.html`
- `blog/partials/_function_pool_form.html`
- `blog/partials/_organization_form_body.html`
- `blog/partials/_organizer_form_body.html`
- `blog/partials/_pool_request_form.html`
- `blog/partials/_role_section.html`
- `blog/partials/_settings_requirements.html`
- `blog/partials/_settings_team_leaders.html`
- `blog/partials/_volunteer_wish_form.html`
- `blog/pgas_certificate_issue.html`
- `blog/tech_notifications.html`
- `blog/tech_special.html`
<!-- generated:end -->

## Что это и как выглядит

Единый виджет выбора «n из m». Выбранные значения — цветные чипы с крестиком, доступные —
чипы ниже, по клику добавляются. Если вариантов больше 40 (`SELECT_INLINE_MAX`), вместо
инлайн-списка открывается общая модалка выбора с поиском и постраничной выдачей.
Поиск — общий `window.searchMatches` (все слова в любом порядке, ё/е, без регистра).

## Как подключить (разметка)

Источник данных — обычный `<select multiple>` (поле Django-формы или руками), виджет
ссылается на него по `id` и сам его прячет:

```django
<div class="category-chips" data-chip-select="{{ form.categories.id_for_label }}"
     data-chip-empty="Категории не выбраны">
  <div class="cat-chips-row" data-chips-selected></div>
  <div class="cat-chips-available-wrap">
    <div class="cat-chips-row" data-chips-available></div>
  </div>
</div>
{{ form.categories }}   {# SelectMultiple; можно <select multiple hidden> #}
```

- `data-chip-empty` / `data-empty-text` — текст, когда ничего не выбрано.
- `data-chip-single` — выбор ровно одного значения ([chip-single](chip-single.md)).
- `data-select-remote="users"` — источник не `<select>`, а сервер ([user-picker](user-picker.md)).
- `<option data-closed>` — значение показывается серым «закрытым» чипом.
- Быстрое создание справочника рядом: кнопка `data-add-ref="category" data-target="<id select>"` (misc.js, `REF_CONFIG`).

Отправляется сам `<select>` — серверная форма ничего не знает о чипах.

## Когда НЕ использовать

- Выбор **людей** → [user-picker](user-picker.md): их тысячи, и искать нужно на сервере, а не в подгруженной порции.
- Короткий фиксированный набор из 2–6 флагов, которые важно видеть все сразу, — допустимы обычные чекбоксы.
- Одиночный выбор из длинного списка — обычный `<select>`.

## Подводные камни

- Инициализация идемпотентна (`data-chips-init`), после AJAX-подгрузки её повторяет `initPageContent` — вручную не вызывай.
- Не пиши свой `indexOf` для поиска по вариантам — только `searchMatches`.
- Голый видимый `<select multiple>` без виджета запрещён храповиком ([select-multiple](select-multiple.md)).
