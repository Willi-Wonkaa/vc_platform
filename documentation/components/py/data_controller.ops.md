# `data_controller.ops`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/ops.py`

> Доступ к данным технического бота: подписчики, очередь событий, журнал действий.

| Публичное имя | Строка | Описание |
|---|---|---|
| `ops_subscribers_qs()` | 16 |  |
| `get_ops_subscriber(telegram_id)` | 20 |  |
| `ops_subscriber_by_username(username)` | 24 |  |
| `bind_ops_subscriber(subscriber, telegram_id, username, full_name)` | 29 | Человек из вайт-листа (добавлен по нику) впервые написал — запоминаем его id. |
| `allow_ops_username(username, added_by)` | 38 |  |
| `deny_ops_username(username)` | 50 |  |
| `save_ops_subscriber(telegram_id)` | 56 |  |
| `set_ops_topic(subscriber, topic, enabled)` | 66 |  |
| `create_ops_event(kind, text, payload)` | 75 |  |
| `pending_ops_events(limit)` | 79 |  |
| `mark_ops_events_sent(ids)` | 83 |  |
| `ops_events_qs()` | 87 |  |
| `create_interaction(source)` | 93 |  |
| `interactions_after(last_id, limit)` | 99 |  |
| `last_interaction_id()` | 103 |  |
| `user_interactions(user, source, limit)` | 107 |  |
| `load_stats(minutes)` | 112 | Нагрузка за последние `minutes` минут. |
| `find_users(query, limit)` | 127 | Пользователь по @нику, telegram_id, телефону, логину, id или ФИО. |
| `recent_users(limit, offset)` | 149 | Люди по последнему действию (свежие сверху): [(user, last_at, tg_name)]. |
| `recent_users_count()` | 166 |  |
| `get_user(pk)` | 170 |  |
| `touch_web_ip(ip, user)` | 176 | Отметить запрос с IP: (запись, новая ли пара «IP + человек»). |
| `user_web_ips(user, limit)` | 188 | IP человека, свежие сверху. |
<!-- generated:end -->

## Когда использовать

## Заметки
