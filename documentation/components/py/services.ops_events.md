# `services.ops_events`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/ops_events.py`

> События для технического бота (ops_bot, 2026-11-13).

| Публичное имя | Строка | Описание |
|---|---|---|
| `is_monitoring(request)` | 33 | REQ-ADM-006: запрос служебного пользователя мониторинга или гостевой запрос самого монитора. |
| `emit(kind, text, payload)` | 41 |  |
| `who(user, username)` | 48 | «Иван Петров (@ivan, id 12)» — как человек виден в сообщениях бота. |
| `client_ip(request)` | 59 |  |
| `request_info(request, response, duration_ms)` | 70 | Всё, что известно о запросе и человеке, — для разбора медленных ответов и ошибок. |
| `track_web_request(request, response, duration_ms)` | 118 | Вызывается middleware после каждого ответа сайта. |
| `client_slow_load(request, duration_ms, page, details)` | 140 | Браузер сообщил: страница грузилась дольше 3 с (сеть + рендер, а не только сервер). |
| `server_error(request, exc_text)` | 148 |  |
| `registration(user, source, request)` | 156 |  |
| `login(user, request, method)` | 164 |  |
| `impersonation(kind, admin, target, request)` | 174 | Начало/конец входа техадмина под пользователем (REQ-ADM-002) → техбот. |
| `track_bot_update()` | 186 |  |
| `user_notification(chat_id, text, kind, ok, error)` | 211 | Бот отправил (или не смог отправить) оповещение пользователю → событие темы |
| `deploy(status, commit, message)` | 235 |  |
| `html(text)` | 243 |  |
| `enabled()` | 247 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
