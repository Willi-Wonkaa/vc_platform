# Диапазон дат

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | ввести период «с — по» |
| Поведение | `blog/static/blog/js/calendar.js` |
| Признак в шаблоне | `data-range-pair\b` |

**Где используется** (0):

- нигде
<!-- generated:end -->

## Что это и как выглядит

Сдвоенный календарь для выбора периода (отчёты): начало и конец выбираются на одном календаре.

## Как подключить (разметка)

```django
<div class="rs-cal-pair" data-range-pair>
  <input type="text" data-range-start value="{{ date_from|date:'Y-m-d' }}" hidden>
  <input type="text" data-range-end value="{{ date_to|date:'Y-m-d' }}" hidden>
</div>
```

Готовый блок периода отчёта — `blog/partials/_report_scope.html`.

## Когда НЕ использовать

- Одна дата — [datepicker](datepicker.md).

## React

`Calendar.jsx::DateRangePicker` — общий диапазон для `ReportScope`; передаёт `change`
на существующий скрытый `startId` только после второго клика. Общий `CalendarUtils.rangeClick`.
