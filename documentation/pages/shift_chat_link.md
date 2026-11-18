# Чат смены

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `shift_chat_link` → `/events/<int:event_id>/shifts/<int:shift_id>/chat/` |
| Вьюха | `blog.views.events.shift_chat_link` (`blog/views/events.py:891`) |
| Шаблоны | `blog/category_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `login_required`, `can_process_applications` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`set_shift_chat_link` ([services.shift_chats](../components/py/services.shift_chats.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Задать ссылку на чат смены — одобренные волонтёры получат её в боте.

## Что видит пользователь

Модалку «Чат смены ДД.ММ: позиция» с одним полем ссылки и кнопкой «Сохранить».

## Действия и куда они ведут

- «Сохранить» → «Чат смены ДД.ММ сохранён. Ссылка ушла в бот одобренным: N.», возврат на
  [карточку позиции](event_detail.md).

## Бизнес-правила

- Задаёт менеджер или тимлид этой функции (`can_process_applications`), иначе 403.
- Рассылку одобренным делает `shift_chats.set_shift_chat_link`; число отправленных показывается
  в сообщении. См. [каталог оповещений](../notifications.md).

## UX: известные проблемы и идеи

- Модалка рендерится шаблоном формы категории (`category_form.html`) — общий шаблон формы.
