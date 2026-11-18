# Правка мероприятия

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_edit` → `/events/groups/<int:group_id>/edit/` |
| Вьюха | `blog.views.events.event_group_edit` (`blog/views/events.py:97`) |
| Шаблоны | `blog/event_group_form.html`<br>`blog/partials/_event_group_form.html`<br>`blog/partials/_sheet_help.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Изменить мероприятие верхнего уровня: название, Добро.ру, шаблон письма, менеджеров, таблицу.

## Что видит пользователь

Модалку «Редактировать мероприятие» с той же формой, что при [создании](event_group_create.md).

## Действия и куда они ведут

- «Сохранить» → [страница мероприятия](event_group_detail.md).

## Бизнес-правила

- Только менеджер/техадмин.
- Позиции мероприятия сохраняются как есть; повторная загрузка таблицы применяется к структуре
  (не проверено, как обрабатываются удалённые в таблице строки).

## UX: известные проблемы и идеи

- Нет сообщения «сохранено».
