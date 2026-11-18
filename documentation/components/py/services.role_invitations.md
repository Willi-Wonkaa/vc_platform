# `services.role_invitations`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/role_invitations.py`

> Многоразовые приглашения: истекает ссылка, выданные роли остаются.

| Публичное имя | Строка | Описание |
|---|---|---|
| `default_hours()` | 21 |  |
| `create_invitation(operator, role, hours)` | 25 |  |
| `get_invitation(token)` | 42 |  |
| `claim_invitation(user, token)` | 59 |  |
| `invitation_rows(operator)` | 68 |  |
| `invitation_detail(operator, invitation_id)` | 78 |  |
| `revoke_invitation(operator, invitation_id)` | 87 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
