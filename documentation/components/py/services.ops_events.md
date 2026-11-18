# `services.ops_events`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/ops_events.py`

> События для технического бота (ops_bot, 2026-11-13).

| Публичное имя | Строка | Описание |
|---|---|---|
| `emit(kind, text, payload)` | 29 |  |
| `who(user, username)` | 36 | «Иван Петров (@ivan, id 12)» — как человек виден в сообщениях бота. |
| `client_ip(request)` | 47 |  |
| `request_info(request, response, duration_ms)` | 58 | Всё, что известно о запросе и человеке, — для разбора медленных ответов и ошибок. |
| `track_web_request(request, response, duration_ms)` | 104 | Вызывается middleware после каждого ответа сайта. |
| `client_slow_load(request, duration_ms, page, details)` | 126 | Браузер сообщил: страница грузилась дольше 3 с (сеть + рендер, а не только сервер). |
| `server_error(request, exc_text)` | 134 |  |
| `registration(user, source, request)` | 142 |  |
| `login(user, request, method)` | 150 |  |
| `track_bot_update()` | 160 |  |
| `deploy(status, commit, message)` | 176 |  |
| `html(text)` | 184 |  |
| `enabled()` | 188 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
