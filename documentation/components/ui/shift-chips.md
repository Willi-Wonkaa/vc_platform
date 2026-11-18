# Своя реализация чипов смен

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | собрать в форме список **новых смен** (дата, время, сколько нужно) |
| Поведение | `blog/static/blog/js/forms.js::initShiftChips` |
| Признак в шаблоне | `data-shift-chips-json\b` |

**Где используется** (1):

- `blog/partials/_event_form_body.html`
<!-- generated:end -->

## Что это и как выглядит

Ввод списка **новых смен** в форме создания мероприятия: уже добавленные смены — чипы с
крестиком, ниже поля одной новой смены (дата — [datepicker](datepicker.md), время —
[timepicker](timepicker.md), сколько нужно), кнопка «＋» добавляет её в список.

## Как подключить (разметка)

`<input type="hidden" name="shifts_json" data-shift-chips-json value="[]">` рядом с
`[data-shift-chips-selected]`, `[data-shift-day]`, `[data-shift-start]`, `[data-shift-end]`,
`[data-shift-needed]`. Сервер валидирует каждую смену отдельно (`EventForm._build_shift_forms`).
Эталон — `blog/partials/_event_form_body.html`.

## Когда НЕ использовать

- Это не выбор из списка — для выбора значений бери [chip-select](chip-select.md).

## Подводные камни

- `initShiftChips` должен отработать **до** `initDatepickers/initTimepickers`.
