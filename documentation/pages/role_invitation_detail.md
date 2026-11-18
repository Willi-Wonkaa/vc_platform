# Детали приглашения

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `role_invitation_detail` → `/management/invitations/<int:invitation_id>/` |
| Вьюха | `blog.views.role_invitations.role_invitation_detail` (`blog/views/role_invitations.py:14`) |
| Шаблоны | `blog/role_invitation_detail.html`<br>`blog/partials/_role_invitation_detail.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `invitation_detail` ([services.role_invitations](../components/py/services.role_invitations.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`role_invitation_list`](role_invitation_list.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

Кто получил роль по конкретной ссылке-приглашению.

## Что видит пользователь

Модалку «Приглашение #N» и таблицу «Получили роль по этой ссылке»: «Пользователь», «Когда
воспользовался, МСК» (свежие сверху).

## Действия и куда они ведут

- Только просмотр; возврат — в [список приглашений](role_invitation_list.md).

## Бизнес-правила

- Только менеджер/техадмин; несуществующее — 404 «Приглашение не найдено.»

## UX: известные проблемы и идеи

- Снять выданную роль отсюда нельзя — это делается в [Настройках](settings.md).
