# Кнопка «📨 Сделать рассылку»

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `text:📨 Сделать рассылку` |
| Хендлер | `cmd_broadcast_menu` (`tg_bot/handlers/manager.py:128`) |
| Тексты | `templates_text/common/no_access.txt`<br>`templates_text/manager/broadcast_empty.txt`<br>`templates_text/manager/broadcast_header.txt`<br>`templates_text/manager/broadcast_item_never.txt`<br>`templates_text/manager/broadcast_item_sent.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | ⚠ не входит ни в один путь CJM |

> Активные (опубликованные) мероприятия — кандидаты для рассылки (bot-update.md §2.4.D).
<!-- generated:end -->

## Зачем

Кнопка меню менеджера, дублирующая [/broadcast](cmd.broadcast.md).

## Что видит пользователь

То же, что [/broadcast](cmd.broadcast.md).

## Бизнес-правила

См. [/broadcast](cmd.broadcast.md).

## UX: известные проблемы и идеи

- Нет.
