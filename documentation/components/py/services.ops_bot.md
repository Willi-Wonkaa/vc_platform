# `services.ops_bot`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/ops_bot.py`

> Логика технического бота (ops_bot, 2026-11-13): доступ, темы, тексты отчётов. Хендлеры (ops_bot/handlers.py) только разбирают вход и отправляют то, что вернул сервис.

| Публичное имя | Строка | Описание |
|---|---|---|
| `h(text)` | 21 |  |
| `access(telegram_id, username, full_name)` | 30 | Подписчик из вайт-листа или None («доступа нет»). Вайт-лист — люди, добавленные |
| `allow(username, by)` | 51 |  |
| `deny(username, me)` | 59 |  |
| `access_text()` | 68 |  |
| `toggle(subscriber, topic)` | 77 |  |
| `settings_text(subscriber)` | 83 |  |
| `load_text(period)` | 90 |  |
| `users_page(page)` | 110 | Список людей по последнему действию: «имя в Telegram · @ник» → выбрать человека. |
| `system_text()` | 123 | Сервер: CPU, память, диск, база, наши процессы. |
| `user_card(user)` | 182 |  |
| `history_page(user, source, page)` | 214 | Страница истории (свежие сверху) и есть ли следующая. |
| `history_file(user, source)` | 224 | Вся история одним текстовым файлом (для разбора). |
| `activity_lines(items)` | 241 | Поток действий: «время · человек · бот/сайт: действие». |
| `status_text(health)` | 250 |  |
| `notification_groups(events, now, window_seconds)` | 278 | События темы notifications → [(ids, текст)] по группам, чьё окно (`window_seconds` от |
<!-- generated:end -->

## Когда использовать

## Заметки
