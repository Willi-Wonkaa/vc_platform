# Выбор времени

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | ввести время |
| Поведение | `blog/static/blog/js/calendar.js` |
| Признак в шаблоне | `data-timepicker\b` |

**Где используется** (2):

- `blog/partials/_event_form_body.html`
- `blog/tech_notifications.html`
<!-- generated:end -->

## Что это и как выглядит

Единый выбор времени (часы:минуты) вместо браузерного `type=time`.

## Как подключить (разметка)

`<input type="text" name="start" value="{{ t|time:'H:i' }}" data-timepicker>`

## Подводные камни

- В форме создания смен поля времени сначала читает [shift-chips](shift-chips.md) — порядок инициализации важен (см. `forms.js::initShiftChips`).
