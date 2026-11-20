# Выбор даты

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | ввести одну дату |
| Поведение | `blog/static/blog/js/calendar.js` |
| Признак в шаблоне | `data-datepicker\b` |

**Где используется** (7):

- `blog/analytics_journeys.html`
- `blog/event_group_dashboard.html`
- `blog/legacy_migration_base.html`
- `blog/legacy_migration_group.html`
- `blog/partials/_event_form_body.html`
- `blog/pgas_certificate_issue.html`
- `blog/tech_notifications.html`
<!-- generated:end -->

## Что это и как выглядит

Единый календарь выбора даты вместо браузерного `type=date`: месяц, навигация,
быстрый выбор года. Даты — через `window.CalendarUtils` (единый источник форматов).

## Как подключить (разметка)

`<input type="text" name="day" value="{{ d|date:'Y-m-d' }}" data-datepicker>`

- `data-dp-popup` — компактный режим для таблиц (поле + всплывающий календарь).
- `data-dp-keep-empty` — пустая дата не подставляется автоматически, доступна очистка.
- `data-dp-default-years-ago="18"` — календарь открывается на N лет назад (дата рождения).

Значение в поле — ISO `YYYY-MM-DD`.

## Когда НЕ использовать

- Период «с — по» — [date-range](date-range.md).

## Подводные камни

- Не форматируй даты в JS вручную — `CalendarUtils.fmt/parseISO/toISO`. На сервере — `services/formatting.py` (`fmt_date`).
