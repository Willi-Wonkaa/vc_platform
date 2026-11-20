# `services.ops_events`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/ops_events.py`

> События для технического бота (ops_bot, 2026-11-13).

| Публичное имя | Строка | Описание |
|---|---|---|
| `emit(kind, text, payload)` | 30 |  |
| `who(user, username)` | 37 | «Иван Петров (@ivan, id 12)» — как человек виден в сообщениях бота. |
| `client_ip(request)` | 48 |  |
| `request_info(request, response, duration_ms)` | 59 | Всё, что известно о запросе и человеке, — для разбора медленных ответов и ошибок. |
| `track_web_request(request, response, duration_ms)` | 107 | Вызывается middleware после каждого ответа сайта. |
| `client_slow_load(request, duration_ms, page, details)` | 129 | Браузер сообщил: страница грузилась дольше 3 с (сеть + рендер, а не только сервер). |
| `server_error(request, exc_text)` | 137 |  |
| `registration(user, source, request)` | 145 |  |
| `login(user, request, method)` | 153 |  |
| `impersonation(kind, admin, target, request)` | 161 | Начало/конец входа техадмина под пользователем (REQ-ADM-002) → техбот. |
| `track_bot_update()` | 173 |  |
| `user_notification(chat_id, text, kind, ok, error)` | 198 | Бот отправил (или не смог отправить) оповещение пользователю → событие темы |
| `deploy(status, commit, message)` | 222 |  |
| `html(text)` | 230 |  |
| `enabled()` | 234 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
