# Привязка тимлида из таблицы

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `sheet_team_leader_bind` → `/events/sheet-leaders/<int:assignment_id>/bind/` |
| Вьюха | `blog.views.event_sheets.sheet_team_leader_bind` (`blog/views/event_sheets.py:81`) |
| Шаблоны | `blog/event_sheet_bind.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `bind_team_leader` ([services.event_sheets](../components/py/services.event_sheets.md))<br>`sheet_leaders_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_sheet`](event_sheet.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Сопоставить имя тимлида из таблицы смен с пользователем платформы, чтобы назначить его на позиции направления.

## Что видит пользователь

Модалку «Тим-лидер: имя из таблицы» с выбором пользователя.

## Действия и куда они ведут

- «Сохранить» → назначение (`bind_team_leader`), возврат на [таблицу смен](event_sheet.md).

## Бизнес-правила

- Только менеджер/техадмин.
- Ошибки сервиса выводятся в форме.

## UX: известные проблемы и идеи

- Нет.
