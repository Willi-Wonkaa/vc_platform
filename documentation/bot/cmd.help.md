# D:/Git/help — что умеет бот

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `/help` |
| Хендлер | `cmd_help` (`tg_bot/handlers/common.py:153`) |
| Тексты | — |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | [Бот — Гость](../journeys/guest-bot.html) — «Справка гостя»<br>[Волонтёр — Telegram-бот @runc_vc_bot](../journeys/volunteer-bot.html) — «Помощь» |
<!-- generated:end -->

## Зачем

Справка по командам, собранная под роль пользователя.

## Что видит пользователь

Гостю — текст `help/guest`. Волонтёру — «Что я умею»: «На смене» (/get_qr, /checkin), «Заявки и мероприятия» (/events, /myapps, /stats, /subscribe), «Сайт» (/weblogin, /webaccess). Тимлиду и менеджеру добавляются свои блоки (`help/team_leader`, `help/manager`), повторяющиеся команды не дублируются; в конце — роль.

## Бизнес-правила

- Перед ответом обновляется список команд чата по роли (`refresh_chat_commands`).

## UX: известные проблемы и идеи

- Нет.
