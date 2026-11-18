# /join/<str:token>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `role_invitation_accept` → `/join/<str:token>/` |
| Вьюха | `blog.views.role_invitations.role_invitation_accept` (`blog/views/role_invitations.py:35`) |
| Шаблоны | `blog/role_invitation_status.html` |
| Доступ | без проверок в коде вьюхи |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | — |
| Сервисы и данные | `claim_invitation` ([services.role_invitations](../components/py/services.role_invitations.md))<br>`get_invitation` ([services.role_invitations](../components/py/services.role_invitations.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | — |
| Куда ведёт | [`dashboard`](dashboard.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
