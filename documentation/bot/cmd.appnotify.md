# D:/Git/appnotify — уведомления о заявках

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `/appnotify` |
| Хендлер | `cmd_appnotify` (`tg_bot/handlers/common.py:387`) |
| Тексты | `templates_text/common/no_access.txt`<br>`templates_text/team_leader/appnotify_off.txt`<br>`templates_text/team_leader/appnotify_on.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | [Бот — Менеджер](../journeys/manager-bot.html) — «Уведомления о заявках»<br>[Бот — Менеджер](../journeys/manager-bot.html) — «Вкл»<br>[Бот — Менеджер](../journeys/manager-bot.html) — «Выкл»<br>[Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Уведомления о заявках»<br>[Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Уведомления вкл»<br>[Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Уведомления выкл» |

> Тумблер уведомлений о новых заявках (`notify_applications`) — только для ТЛ/менеджера. Волонтёру команда недоступна: ему заявки не приходят в принципе (tg-bot.md §5.5, §7).
<!-- generated:end -->

## Зачем

Тимлид или менеджер включает или выключает карточки новых заявок в боте.

## Что видит пользователь

«Уведомления о новых заявках включены: буду присылать карточку каждой новой заявки на твои мероприятия (а если ты менеджер — на все)» или «…выключены… Сами заявки по-прежнему видны в /myevents и /allapplications». Волонтёру — «У тебя нет доступа к этому действию.»

## Бизнес-правила

- Переключает флаг `notify_applications` (`toggle_application_notifications`).
- Тимлиду — заявки своих позиций, менеджеру — все. См. [каталог оповещений](../notifications.md).

## UX: известные проблемы и идеи

- Нет.
