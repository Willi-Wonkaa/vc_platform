# Приглашения на роль

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `role_invitation_list` → `/management/invitations/` |
| Вьюха | `blog.views.role_invitations.role_invitation_list` (`blog/views/role_invitations.py:9`) |
| Шаблоны | `blog/role_invitations.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `invitation_rows` ([services.role_invitations](../components/py/services.role_invitations.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`role_invitation_create`](role_invitation_create.md) |
| Куда ведёт | [`role_invitation_create`](role_invitation_create.md), [`role_invitation_detail`](role_invitation_detail.md), `role_invitation_revoke` |
<!-- generated:end -->

## Зачем страница

Список ссылок-приглашений на роль тимлида или менеджера: кто создал, до когда действует,
сколько раз использована.

## Что видит пользователь

«Приглашения», кнопка «Создать ссылку», пояснение («Ссылка выдаёт выбранную роль после входа
или регистрации. До окончания срока ей могут воспользоваться несколько пользователей. Полученные
права сохраняются.») и таблица: «Роль», «Создал», «Действует до, МСК», «Использований»,
«Статус», «Открыть», «Отозвать ссылку».

## Действия и куда они ведут

- «Создать ссылку» → [создание приглашения](role_invitation_create.md).
- «Открыть» → [детали приглашения](role_invitation_detail.md).
- «Отозвать ссылку» → `role_invitation_revoke`, возврат в список.

## Бизнес-правила

- Только менеджер/техадмин.
- Активна, если не отозвана и не истекла.
- Отзыв не снимает уже выданные роли.

## UX: известные проблемы и идеи

- Сам токен после создания больше не показывается (хранится хэш) — потерянную ссылку не
  восстановить, только создать новую.
