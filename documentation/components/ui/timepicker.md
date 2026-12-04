# Выбор времени

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | ввести время |
| Поведение | `blog/static/blog/js/calendar.js` |
| Признак в шаблоне | `data-timepicker\b` |

**Где используется** (1):

- `blog/partials/_event_form_body.html`
<!-- generated:end -->

## Что это и как выглядит

Единый выбор времени (часы:минуты) вместо браузерного `type=time`.

## Как подключить (разметка)

`<input type="text" name="start" value="{{ t|time:'H:i' }}" data-timepicker>`

## Подводные камни

- В форме создания смен поля времени сначала читает [shift-chips](shift-chips.md) — порядок инициализации важен (см. `forms.js::initShiftChips`).

## React

`Calendar.jsx::TimePicker` — общий контролируемый выбор времени (очередь уведомлений),
портал в body, общий `CalendarUtils.timeOptions`, очистка слушателей при размонтировании.
Динамические смены пока используют существующий адаптер.
