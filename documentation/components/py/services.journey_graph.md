# `services.journey_graph`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/journey_graph.py`

> REQ-STAT-002: граф пользовательских путей (теханалитика).

| Публичное имя | Строка | Описание |
|---|---|---|
| `normalize_step(log)` | 29 | (source, step) или None, если событие не шаг (POST, ajax, редиректы, ошибки). |
| `identity(log)` | 51 |  |
| `update_new_logs()` | 62 | Обрабатывает события после курсора. Возвращает число обработанных событий. |
| `graph_data(role_list, source_list, date_from, date_to, top)` | 108 | Узлы и рёбра для выбранных ролей/площадок (пусто = все). Площадка фильтрует узлы: |
| `person_path(user_id, date_from, date_to, limit)` | 131 |  |
| `parse_range(raw_from, raw_to, default_days)` | 139 | ISO-даты из query → (date_from, date_to); по умолчанию последние `default_days` дней. |
<!-- generated:end -->

## Когда использовать

## Заметки
