# Кнопка «🔑 Войти»

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `btn:LOGIN_BUTTON` |
| Хендлер | `cmd_or_cb_tg_login` (`tg_bot/handlers/common.py:186`) |
| Тексты | `templates_text/common/login_ask_name.txt` |
| Проверки доступа | — |
| Кнопки ведут в | `cb:tg_login` → `cmd_or_cb_tg_login` |
| Пути CJM | ⚠ не входит ни в один путь CJM |

> «Вход через Telegram» — узнавание гостя по прошлым заявкам (bot-update.md §2.1.B, узел `login`). Сначала пробуем найти кандидата по текущему username; если username сменился (переименовался в Telegram) и совпадения нет — просим ФИО на этом же экране и ищем по нему тоже (та же логика матчинга, что и у заявок: username → ФИО).
<!-- generated:end -->

## Зачем

Кнопка меню гостя, дублирующая [/login](cmd.login.md).

## Что видит пользователь

То же, что [/login](cmd.login.md).

## Бизнес-правила

См. [/login](cmd.login.md).

## UX: известные проблемы и идеи

- Нет.
