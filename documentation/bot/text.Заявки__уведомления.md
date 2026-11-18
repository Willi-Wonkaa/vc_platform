# Кнопка «🔔 Заявки: уведомления»

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `text:🔔 Заявки: уведомления` |
| Хендлер | `cmd_appnotify` (`tg_bot/handlers/common.py:385`) |
| Тексты | `templates_text/common/no_access.txt`<br>`templates_text/team_leader/appnotify_off.txt`<br>`templates_text/team_leader/appnotify_on.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | ⚠ не входит ни в один путь CJM |

> Тумблер уведомлений о новых заявках (`notify_applications`) — только для ТЛ/менеджера. Волонтёру команда недоступна: ему заявки не приходят в принципе (tg-bot.md §5.5, §7).
<!-- generated:end -->

## Зачем

Кнопка меню тимлида и менеджера, дублирующая [/appnotify](cmd.appnotify.md).

## Что видит пользователь

То же, что [/appnotify](cmd.appnotify.md).

## Бизнес-правила

См. [/appnotify](cmd.appnotify.md).

## UX: известные проблемы и идеи

- Нет.
