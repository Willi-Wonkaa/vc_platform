# `services.handouts`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/handouts.py`

> Общие операции выдачи для QR и таблицы позиции; данные только через контроллер.

| Публичное имя | Строка | Описание |
|---|---|---|
| `change_handout(user, shift, operator, kind, checked, at)` | 10 | Применить состояние выдачи после проверки вызывающим сервисом участия и ACL. |
| `position_handouts(event)` | 27 | Два запроса на всю позицию вместо запросов для каждой строки каждой смены. |
| `set_participation_handout(operator, participation_id, kind, checked)` | 35 |  |
| `presence_stats(rows)` | 49 | Явка и обед смены по строкам таблицы набора (только принятые на смену). |
<!-- generated:end -->

## Когда использовать

## Заметки
