# /login

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `/login` |
| Хендлер | `cmd_or_cb_tg_login` (`tg_bot/handlers/common.py:166`) |
| Тексты | `templates_text/common/login_ask_name.txt` |
| Проверки доступа | — |
| Кнопки ведут в | `cb:tg_login` → `cmd_or_cb_tg_login` |
| Пути CJM | [Бот — Гость](../journeys/guest-bot.html) — «Вход через Telegram»<br>[Волонтёр — Telegram-бот @runc_vc_bot](../journeys/volunteer-bot.html) — «Вход по прошлым заявкам» |

> «Вход через Telegram» — узнавание гостя по прошлым заявкам (bot-update.md §2.1.B, узел `login`). Сначала пробуем найти кандидата по текущему username; если username сменился (переименовался в Telegram) и совпадения нет — просим ФИО на этом же экране и ищем по нему тоже (та же логика матчинга, что и у заявок: username → ФИО).
<!-- generated:end -->

## Зачем

## Что видит пользователь

## Бизнес-правила

## UX: известные проблемы и идеи
