# Создать приглашение на роль

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `role_invitation_create` → `/management/invitations/new/` |
| Вьюха | `blog.views.role_invitations.role_invitation_create` (`blog/views/role_invitations.py:21`) |
| Шаблоны | `blog/role_invitation_form.html`<br>`blog/partials/_modal_form.html`<br>`blog/role_invitation_created.html`<br>`blog/partials/_role_invitation_created.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [copy-text](../components/ui/copy-text.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `create_invitation` ([services.role_invitations](../components/py/services.role_invitations.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`role_invitation_list`](role_invitation_list.md) |
| Куда ведёт | [`role_invitation_list`](role_invitation_list.md) |
<!-- generated:end -->

## Зачем страница

Создать ссылку, по которой человек сам получит роль тимлида или менеджера после входа.

## Что видит пользователь

Модалку «Создать ссылку приглашения»: «Выдаваемая роль» (Тим-лидер / Менеджер) и «Срок
действия ссылки, часов». После создания — «Ссылка выдаёт права: роль», «Действует до …», сама
ссылка с кнопкой «Скопировать» и «К списку приглашений».

## Действия и куда они ведут

- Ссылку отправляют человеку; он открывает [принятие приглашения](role_invitation_accept.md).

## Бизнес-правила

- Только менеджер/техадмин.
- Срок по умолчанию — константа `role_invitation_default_hours` (12 ч); должен быть > 0.
- Хранится только хэш токена; ответ со ссылкой без кэша и без Referer.

## UX: известные проблемы и идеи

- Ссылку видно только один раз — сразу после создания.
