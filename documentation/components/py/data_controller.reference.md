# `data_controller.reference`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/reference.py`

> Доступ к данным: справочные и вспомогательные сущности — фидбек мероприятий, комментарии к пользователям, история/журнал чарна, инциденты, сезоны, константы.

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_churn_history(user, season, churn_score)` | 16 |  |
| `create_churn_log(user, reason, delta, new_value, actor_user, event, note)` | 20 | Записывает событие изменения churn в журнал (ChurnLog). Тонкая обёртка — фильтр |
| `resolve_incidents(kind, related_user, resolved_by)` | 35 | Помечает открытые инциденты данного вида по пользователю решёнными. Возвращает |
| `create_incident(kind, text, related_user, related_event)` | 47 | Создаёт инцидент для раздела «Главное» менеджера (коллизия TG, меро идёт, запрос |
| `resolve_incident_by_id(incident_id, resolved_by)` | 57 | Помечает инцидент решённым по id (если ещё открыт). Возвращает True, если обновил. |
| `create_user_comment(target_user, author, text, event)` | 67 |  |
| `create_feedback(author, event, rating, comment)` | 71 |  |
| `update_feedback_comment(feedback_id, comment)` | 75 | Дополняет ранее созданный фидбек текстовым комментарием (бот: сначала оценка, |
| `create_season(start_date, end_date)` | 81 |  |
| `get_feedbacks(event_id, author_id)` | 85 |  |
| `has_feedback(author_id, event_id)` | 94 |  |
| `get_own_feedback(author_id, feedback_id)` | 99 | Оценка автора по id; без id — его последняя оценка. |
| `set_feedback_comment_request(feedback, requested)` | 107 | Бот ждёт комментарий к этой оценке (у автора ждёт не больше одной). |
| `open_comment_feedback(author_id, since)` | 115 |  |
| `save_feedback_comment(feedback, comment)` | 120 |  |
| `feedback_requested_for_event(user_id, event_id)` | 127 | Запрос оценки этого мероприятия человеку уже уходил (по любой его смене). |
| `get_seasons()` | 134 |  |
| `get_churn_history(user_id, season_id)` | 138 |  |
| `get_user_comments(target_user_id)` | 147 |  |
| `get_const(name, default)` | 154 |  |
| `get_all_consts()` | 163 |  |
| `get_or_create_pgas_template()` | 167 | Синглтон-шаблон справки ПГАС (первый/создать). Ленивое заполнение дефолтным |
<!-- generated:end -->

## Когда использовать

## Заметки
