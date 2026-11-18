# Правка позиции

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_edit` → `/events/<int:event_id>/edit/` |
| Вьюха | `blog.views.events.event_edit` (`blog/views/events.py:591`) |
| Шаблоны | `blog/event_form.html`<br>`blog/partials/_event_form_body.html`<br>`blog/partials/_role_plan_editor.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [datepicker](../components/ui/datepicker.md), [modal-form](../components/ui/modal-form.md), [shift-chips](../components/ui/shift-chips.md), [timepicker](../components/ui/timepicker.md) |
| Сервисы и данные | `send_pending_approval_links` ([services.notifications](../components/py/services.notifications.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Назначить персонал» |
| Откуда ведут ссылки | [`event_detail`](event_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Изменить позицию: описание, локацию, чат, тимлидов, менеджера, план ролей, поля закрытия.

## Что видит пользователь

Модалку «Редактировать: позиция» с формой как при [создании](event_create.md) плюс поля
закрытия: «Людей получили помощь», «Внутренний комментарий», «Шаблон благодарственного письма».

## Действия и куда они ведут

- «Сохранить» → «Позиция обновлена.», возврат на [карточку позиции](event_detail.md).

## Бизнес-правила

- Только менеджер/техадмин.
- Завершённую позицию править нельзя (403) — сначала «✏️ Редактировать (явку, часы, набор)» на
  карточке (`event_reopen`).
- После сохранения одобренным, у кого не было ссылки на чат или Добро.ру, досылаются ссылки
  (`send_pending_approval_links`). См. [каталог оповещений](../notifications.md).

## UX: известные проблемы и идеи

- Сменить тимлида можно только здесь — на карточке позиции отдельной кнопки нет.
