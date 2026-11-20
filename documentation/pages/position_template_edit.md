# Правка позиции пула

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `position_template_edit` → `/categories/positions/<int:template_id>/edit/` |
| Вьюха | `blog.views.settings_hub.position_template_edit` (`blog/views/settings_hub.py:439`) |
| Шаблоны | `blog/category_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `position_templates_qs` ([data_controller.legacy_migration](../components/py/data_controller.legacy_migration.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | — |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Переименовать типовую позицию или перенести её в другую функцию.

## Что видит пользователь

Модалку «Редактировать: название» с полями функция и название; кнопка «Сохранить».

## Действия и куда они ведут

- «Сохранить» → «Позиция пула обновлена.», возврат в [Настройки](settings.md) на вкладку «Функции и позиции».
- Удаление — `position_template_delete` (POST): «Позиция „…“ удалена из пула.»

## Бизнес-правила

- Только менеджер/техадмин.
- Уже созданные позиции мероприятий не меняются — пул только подсказка.

## UX: известные проблемы и идеи

- Нет.
