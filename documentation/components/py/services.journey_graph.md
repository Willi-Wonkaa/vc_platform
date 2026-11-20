# `services.journey_graph`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/journey_graph.py`

> REQ-STAT-002 / REQ-STAT-003: граф пользовательских путей (теханалитика), версия 2.

| Публичное имя | Строка | Описание |
|---|---|---|
| `normalize_step(log)` | 45 | (source, step) или None, если событие не шаг (POST, ajax, редиректы, ошибки). |
| `identity(log)` | 67 |  |
| `default_gap()` | 78 |  |
| `update_new_logs()` | 82 | Обрабатывает события после курсора. Возвращает число обработанных событий. |
| `parse_gap(raw)` | 136 | Порог разрыва сессии в минутах из query; мусор/0 → значение из `Const`. |
| `gap_choices()` | 145 | Варианты порога для интерфейса (+ значение из `Const`, если его нет в списке). |
| `split_sessions(steps, gap_min)` | 154 | steps — [(source, step, at)] одного человека по времени → список сессий: пауза |
| `graph_data(role_list, source_list, date_from, date_to, gap_min, top)` | 171 | Узлы и рёбра (с числами) для выбранных ролей/площадок (пусто = все) и порога сессии. |
| `person_sessions(user_id, date_from, date_to, gap_min)` | 244 | Путь человека: сессии (по выбранному порогу) с шагами по времени. |
| `parse_range(raw_from, raw_to, default_days)` | 263 | ISO-даты из query → (date_from, date_to); по умолчанию последние `default_days` дней. |
<!-- generated:end -->

## Когда использовать

## Заметки
