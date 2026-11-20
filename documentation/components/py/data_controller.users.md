# `data_controller.users`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/users.py`

> Доступ к данным: пользователи и ролевые записи (менеджер / тим-лидер).

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_user(telegram_id, telegram_username, first_name, last_name, middle_name, phone, email, vk_username, birthday, about, status, comment, login)` | 15 | Создает пользователя через кастомный менеджер. |
| `get_user_by_telegram_id(telegram_id)` | 54 |  |
| `get_user_by_id(user_id)` | 58 | Пользователь по первичному ключу или None (мягкий вариант для сервисов бота). |
| `get_user_by_login(login)` | 63 | Пользователь по веб-логину (точное совпадение) или None. Для веб-аутентификации. |
| `is_login_taken(login, exclude_user_id)` | 68 | Занят ли веб-логин (регистронезависимо) кем-то, кроме указанного пользователя. |
| `get_or_create_user_by_telegram_id(telegram_id, telegram_username, first_name, last_name)` | 76 | Первое касание бота (tg-bot.md §3.1): создаёт пользователя-гостя, если его ещё нет. |
| `find_candidate_user_by_telegram(username, first_name, last_name, exclude_user_id)` | 127 | Кандидат «мы тебя знаем» для узнавания гостя по Telegram (bot-update.md §2.1.B): |
| `sync_user_from_applications(user)` | 151 | Синхронизирует профиль с ранее поданными заявками того же человека: заполняет |
| `update_user_fields(user)` | 197 | Точечное обновление полей пользователя (например, при регистрации в боте). |
| `set_user_status(user, status)` | 207 | Меняет статус допуска пользователя (active/inactive/blacklisted) и, опционально, |
| `set_user_verification(user)` | 225 | Проставляет/снимает менеджерскую верификацию для справки ПГАС. `verified_at=None` |
| `get_users(name, telegram_username, telegram_id, phone)` | 239 |  |
| `upsert_service_user(login, password, first_name, last_name)` | 257 | REQ-ADM-006: служебный волонтёр для мониторинга — создать или обновить пароль/имя. |
| `create_manager(user, assigned_by, total_events, season_events)` | 279 | Выдает роль менеджера. У менеджера всегда есть и профиль тим-лидера |
| `create_team_leader(user, assigned_by, total_events, season_events)` | 298 | Выдает роль тим-лидера. |
| `get_managers(user_id, is_active_only)` | 313 |  |
| `reset_all_season_counters()` | 325 | Обнуляет сезонные счётчики (season_hours/season_event_count) у ВСЕХ пользователей |
| `role_qs(kind)` | 333 | Ленивый queryset ролевой записи по виду ('team_lead'/'manager') — для сервиса |
| `create_role(kind, user, assigned_by)` | 340 | Создаёт ролевую запись нужного вида. Бизнес-правило «менеджер ⇒ и тим-лидер» |
| `revoke_roles(kind, users)` | 348 | Снимает активные роли `kind` у переданных пользователей (bulk). Возвращает список |
| `has_active_role(kind, user)` | 360 |  |
| `get_team_leaders(user_id, is_active_only)` | 364 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
