# `data_controller.analytics`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/analytics.py`

> Доступ к данным: техническая аналитика (телеметрия техадмин-дашборда).

| Публичное имя | Строка | Описание |
|---|---|---|
| `touch_web_session(session_key, seen_at)` | 13 |  |
| `get_web_session(session_key)` | 17 |  |
| `get_or_create_web_session(session_key)` | 21 | Веб-сессия для трекинга активности: get-or-create по ключу сессии, затем |
| `create_web_page_view(web_session, path, view_name)` | 39 |  |
| `set_page_view_duration(page_view_id, session_key, duration_ms)` | 45 |  |
| `set_page_view_load_ms(page_view_id, load_ms)` | 51 |  |
| `create_button_click()` | 55 | Клик по кнопке (веб или бот). У бота нет веб-сессии — `web_session=None`. |
| `create_bot_session_ping(user)` | 64 | Пинг активности пользователя в боте (телеметрия онлайна для дашборда). |
| `downtimes_since(since)` | 70 |  |
| `create_downtime(kind, started_at, ended_at, comment)` | 74 |  |
| `delete_downtime(downtime_id)` | 80 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
