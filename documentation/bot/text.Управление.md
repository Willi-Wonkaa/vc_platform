# Кнопка «⚙️ Управление»

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `text:⚙️ Управление` |
| Хендлер | `cmd_allapplications` (`tg_bot/handlers/manager.py:32`) |
| Тексты | `templates_text/common/no_access.txt`<br>`templates_text/manager/all_apps.txt`<br>`templates_text/manager/all_apps_empty.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | ⚠ не входит ни в один путь CJM |
<!-- generated:end -->

## Зачем

Кнопка меню менеджера, дублирующая [/allapplications](cmd.allapplications.md).

## Что видит пользователь

То же, что [/allapplications](cmd.allapplications.md).

## Бизнес-правила

См. [/allapplications](cmd.allapplications.md).

## UX: известные проблемы и идеи

- Название кнопки («Управление») не совпадает с содержанием (список заявок).
