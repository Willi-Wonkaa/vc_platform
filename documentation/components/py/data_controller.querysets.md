# `data_controller.querysets`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/querysets.py`

> Базовые ленивые queryset'ы для аналитики (отчёты) + скалярные срезы.

| Публичное имя | Строка | Описание |
|---|---|---|
| `events_qs()` | 24 |  |
| `event_shifts_qs()` | 28 |  |
| `participations_qs()` | 32 |  |
| `applications_qs()` | 36 |  |
| `application_shift_decisions_qs()` | 40 |  |
| `event_staff_qs()` | 44 |  |
| `users_qs()` | 48 |  |
| `users_ranked_qs(order)` | 52 | Ленивый queryset пользователей для виджета выбора (data-select-remote="users"): |
| `feedbacks_qs()` | 63 |  |
| `managers_qs()` | 67 |  |
| `team_leaders_qs()` | 71 |  |
| `dobro_ru_shared_links_qs()` | 75 |  |
| `locations_qs()` | 81 |  |
| `organizations_qs()` | 85 |  |
| `organizers_qs()` | 89 |  |
| `event_categories_qs()` | 93 | Тематические категории забегов (kind=category): достижения, отчёты, чипы формы. |
| `event_functions_qs()` | 98 | Функции из ФиП (kind=function): у позиции одна, к ней привязан пул ролей. |
| `event_category_maps_qs()` | 103 | Связи позиция → функция пула (ленивый queryset). |
| `event_perks_qs()` | 108 |  |
| `requirements_qs()` | 112 |  |
| `seasons_qs()` | 116 |  |
| `user_requirement_exceptions_qs()` | 120 |  |
| `incidents_qs()` | 124 |  |
| `churn_history_qs()` | 128 |  |
| `application_change_logs_qs()` | 132 |  |
| `user_comments_qs()` | 136 |  |
| `organizer_interactions_qs()` | 140 |  |
| `web_sessions_qs()` | 145 |  |
| `web_page_views_qs()` | 149 |  |
| `button_click_events_qs()` | 153 |  |
| `bot_session_pings_qs()` | 157 |  |
| `get_current_season()` | 161 | Текущий сезон (последний начавшийся) или None — для сезонных срезов отчётов. |
<!-- generated:end -->

## Когда использовать

## Заметки
