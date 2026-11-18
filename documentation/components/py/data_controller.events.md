# `data_controller.events`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/events.py`

> Доступ к данным: мероприятия, смены, категории, staff, публикация и рассылка.

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_event_category(name, kind)` | 20 |  |
| `set_function_default_categories(function, categories)` | 26 | Категории, которые функция проставляет позиции при выборе (настройки пула). |
| `create_event_perk(name)` | 32 |  |
| `create_event(title, location, organization, organizer, description, chat_link, post_in_chanel_link, event_status, people_helped, dobro_ru_link_kind, dobro_ru_link, dobro_ru_shared_link)` | 36 |  |
| `create_dobro_ru_shared_link(title, url, link_type, period_hint, is_active)` | 66 |  |
| `add_category_to_event(event, category)` | 78 |  |
| `add_perk_to_event(event, perk)` | 82 |  |
| `create_event_shift(event, day, start_time, end_time, volunteer_needed, location)` | 86 |  |
| `assign_staff_to_event(event, user, role)` | 104 |  |
| `get_event_categories(name_filter)` | 108 |  |
| `get_event_perks(name_filter)` | 115 |  |
| `get_events(title_filter)` | 122 |  |
| `get_open_events(limit)` | 129 | Опубликованные меро хотя бы с одной сменой с открытым набором (tg-bot.md §4.1). |
| `get_unpublished_events()` | 145 | Мероприятия, сформированные на сайте, но ещё не опубликованные (bot-update.md |
| `publish_event(event)` | 155 | Публикует мероприятие: проставляет `published_at` (тонкая обёртка, зеркалит |
| `get_broadcastable_events()` | 164 | Опубликованные, ещё не завершённые мероприятия — кандидаты для рассылки |
| `mark_event_broadcast_sent(event)` | 174 | Проставляет `broadcast_sent_at` при ПЕРВОЙ рассылке по мероприятию (повторные |
| `get_active_events()` | 182 | Не завершённые меро (для карточек с контактами организатора у менеджера). |
| `get_event_categories_map(event_id)` | 190 |  |
| `get_event_perks_map(event_id)` | 197 |  |
| `get_event_shifts(event_id)` | 204 |  |
| `get_event_staff(event_id, user_id)` | 211 |  |
| `get_event_by_id(event_id)` | 220 |  |
| `active_team_leader_users_qs()` | 225 | Пользователи с активной ролью тим-лидера (team_leaders, revoked_at IS NULL), |
| `active_manager_users_qs()` | 233 | Пользователи с активной ролью менеджера (managers, revoked_at IS NULL). |
| `events_open_for_application_qs()` | 240 | Опубликованные меро с хотя бы одной будущей сменой, не завершённые вручную — |
| `events_with_open_shifts()` | 251 | Меро, у которых есть хотя бы одна смена с открытым набором — для ленивого |
| `event_categories_for_event(event)` | 257 | Категории (kind=category), привязанные к меро — initial чипов формы. |
| `event_perks_for_event(event)` | 262 | Плюшки, привязанные к меро (для initial чипов формы редактирования). |
| `event_requirements_for_event(event)` | 267 |  |
| `event_staff_users(event, staff_role)` | 271 | Пользователи, назначенные на меро в данной роли staff (team_lead/manager). |
| `organizer_organization_link_pairs()` | 278 | Пары (organization_id, organizer_id) всех связей — для зависимой фильтрации |
| `sync_event_categories(event, selected)` | 285 | Приводит категории (kind=category) меро к выбранному набору; функцию не трогает. |
| `set_event_function(event, function)` | 292 | Функция позиции — ровно одна связь вида function. |
| `sync_event_perks(event, selected)` | 299 | Приводит плюшки меро к выбранному набору (снять лишние, добавить новые). |
| `sync_event_requirements(event, selected)` | 306 |  |
| `prune_event_staff(event, staff_role, keep_user_ids)` | 312 | Снимает назначения staff данной роли, кроме пользователей из keep_user_ids. |
| `add_event_staff(event, user, staff_role)` | 317 | Назначает пользователя на меро в роли staff (идемпотентно). True, если создано. |
| `prune_event_manager(event, selected_user)` | 323 | Снимает всех менеджеров меро, кроме выбранного (None → снять всех). |
| `has_active_team_leader_role(user)` | 328 |  |
| `create_team_leader_role(user, assigned_by)` | 332 |  |
| `get_or_create_organizer_organization_link(organizer, organization)` | 336 |  |
| `publish_events(event_ids, operator)` | 340 |  |
| `open_shifts_recruitment(shift_ids, operator)` | 348 |  |
| `close_shifts_recruitment(shift_ids, operator)` | 355 |  |
| `mark_event_finished(event, people_helped, operator)` | 362 | Завершить позицию: finished + people_helped (единственное ручное состояние). |
<!-- generated:end -->

## Когда использовать

## Заметки
