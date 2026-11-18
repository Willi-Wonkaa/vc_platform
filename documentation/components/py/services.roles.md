# `services.roles`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/roles.py`

> Резолвинг ролей и контекстных прав тим-лидера (access-control.md).

| Публичное имя | Строка | Описание |
|---|---|---|
| `is_manager(user)` | 12 |  |
| `is_tech_admin(user)` | 18 | Технический администратор — не бизнес-роль, а закрытый список telegram_id |
| `has_manager_access(user)` | 28 | Есть ли у пользователя фактические права менеджера — реальная роль ИЛИ |
| `is_team_leader(user)` | 41 |  |
| `is_temp_team_leader(user)` | 47 | REQ-ROLE-001: временный тимлид — назначен тимлидом на незавершённую позицию, но без |
| `is_team_leader_of_event(user, event_id)` | 56 | Является ли user активным тим-лидером конкретного мероприятия. |
| `can_process_applications(user, event_id)` | 65 | Менеджер (и тех.админ) — на всех меро; тим-лидер — только на своих (правило 3 db.md). |
| `is_team_lead_in_event_group(user, event_group_id)` | 70 | Тим-лидер хотя бы одной функции этого мероприятия (верхнего уровня). |
| `can_view_event_staff_data(user, event)` | 79 | Видеть набор, людей в сменах и тим-лидеров функции (только просмотр): менеджер, |
| `can_manage_event(user)` | 88 | CRUD мероприятий, назначение персонала — менеджер (и тех.админ). |
| `has_extended_access_to_profile(viewer, target)` | 93 | Расширенный + внутренний профиль чужого волонтёра (access-control.md, правило 5): |
| `account_is_complete(user)` | 125 | «Заполненный аккаунт» — минимум, при котором пользователь может подать заявку: |
| `has_contact_method(user)` | 145 | REQ-APP-002: заполнен ли хотя бы один способ связи — телефон, ник Telegram, |
| `can_apply(user)` | 155 | REQ-APP-002: можно ли подать заявку — известно имя и есть хотя бы один способ |
| `application_missing_fields(user)` | 163 | Что заполнить, чтобы подать заявку (для плашки/сообщения). |
| `account_missing_fields(user)` | 173 | Список человекочитаемых названий обязательных для заявки полей, которых не |
| `role_label(user, viewer)` | 189 | Подпись роли. Временный тимлид (REQ-ROLE-001) для себя и волонтёров — «Тим-лидер», |
| `role_slug(user)` | 201 | Машиночитаемый слаг роли (аналитика/фильтры) — 'manager'/'team_leader'/'volunteer'. |
| `full_role_slug(user)` | 210 | Подробная роль для графа путей (REQ-STAT-002): guest/volunteer/temp_team_lead/team_leader/ |
| `users_without_role(kind)` | 232 | Волонтёры, у которых сейчас НЕТ активной роли `kind` ('team_lead'/'manager') — |
| `users_with_role(kind)` | 239 | Пользователи с активной ролью `kind` — кандидаты для снятия роли. |
| `assign_role(kind, users, assigned_by)` | 246 | Выдаёт роль `kind` каждому из `users`, у кого её ещё нет. Возвращает список |
| `revoke_role(kind, users, revoked_by)` | 279 | Снимает активную роль `kind` у каждого из `users`. Возвращает список |
| `temp_team_lead_positions()` | 292 | Незавершённые позиции для выбора «временный тимлид» в настройках: [(id, «Мероприятие — позиция»)]. |
| `assign_temp_team_leader(position, user, assigned_by)` | 300 | REQ-ROLE-003: назначить тимлидом позиции (без глобальной роли — временный тимлид). |
<!-- generated:end -->

## Когда использовать

## Заметки
