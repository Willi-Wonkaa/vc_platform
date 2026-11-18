# `services.charts`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/charts.py`

> Рендер графиков в PNG (matplotlib) для встраивания в PDF-отчёты как <img data:...> (reports_template.md, WeasyPrint не умеет canvas/JS-графики — только растровые/SVG картинки).

| Публичное имя | Строка | Описание |
|---|---|---|
| `bar_chart(labels, values, title, xlabel, ylabel, figsize, color)` | 23 |  |
| `line_chart(x, y, title, xlabel, ylabel, figsize, color)` | 38 |  |
| `funnel_chart(stages, title, figsize)` | 52 | stages: [(label, value), ...] по убыванию. |
| `histogram_chart(labels, counts, threshold_label, title, figsize)` | 63 |  |
| `event_timeline_chart(milestones, applications, figsize)` | 75 | График «Жизнь мероприятия» (reports_template.md): вертикальные засечки событий |
<!-- generated:end -->

## Когда использовать

## Заметки
