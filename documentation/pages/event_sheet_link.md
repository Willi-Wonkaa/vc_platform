# Связать таблицу смен

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_sheet_link` → `/events/groups/<int:group_id>/sheet/link/` |
| Вьюха | `blog.views.event_sheets.event_sheet_link` (`blog/views/event_sheets.py:20`) |
| Шаблоны | `blog/event_sheet_import.html`<br>`blog/partials/_event_sheet_import.html`<br>`blog/partials/_sheet_help.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `apply_prepared_sheet` ([services.event_sheets](../components/py/services.event_sheets.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`event_sheet`](event_sheet.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Загрузить XLSX-план (вкладка «Смены») или указать Google Таблицу — направления, позиции, смены и ответственные создадутся автоматически.

## Что видит пользователь

Модалку «Связать таблицу»: пояснение, загрузка XLSX или ссылка на Google Таблицу. Подсказка: неизвестные имена тимлидов можно привязать вручную.

## Действия и куда они ведут

- «Сохранить» → применение плана (`apply_prepared_sheet`), переход на [таблицу смен](event_sheet.md); ошибка — в форме.

## Бизнес-правила

- Только менеджер/техадмин.
- Та же загрузка доступна в форме [мероприятия](event_group_create.md).

## UX: известные проблемы и идеи

- Нет.
