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
| `users_qs()` | 48 | Люди платформы. Служебные аккаунты (мониторинг, REQ-ADM-006) — исключены: их нет |
| `users_ranked_qs(order)` | 54 | Ленивый queryset пользователей для виджета выбора (data-select-remote="users"): |
| `feedbacks_qs()` | 65 |  |
| `managers_qs()` | 69 |  |
| `team_leaders_qs()` | 73 |  |
| `dobro_ru_shared_links_qs()` | 77 |  |
| `locations_qs()` | 83 |  |
| `organizations_qs()` | 87 |  |
| `organizers_qs()` | 91 |  |
| `event_categories_qs()` | 95 | Тематические категории забегов (kind=category): достижения, отчёты, чипы формы. |
| `event_functions_qs()` | 100 | Функции из ФиП (kind=function): у позиции одна, к ней привязан пул ролей. |
| `event_category_maps_qs()` | 105 | Связи позиция → функция пула (ленивый queryset). |
| `event_perks_qs()` | 110 |  |
| `requirements_qs()` | 114 |  |
| `seasons_qs()` | 118 |  |
| `user_requirement_exceptions_qs()` | 122 |  |
| `incidents_qs()` | 126 |  |
| `churn_history_qs()` | 130 |  |
| `application_change_logs_qs()` | 134 |  |
| `user_comments_qs()` | 138 |  |
| `organizer_interactions_qs()` | 142 |  |
| `web_sessions_qs()` | 147 |  |
| `web_page_views_qs()` | 151 |  |
| `button_click_events_qs()` | 155 |  |
| `bot_session_pings_qs()` | 159 |  |
| `get_current_season()` | 163 | Текущий сезон (последний начавшийся) или None — для сезонных срезов отчётов. |
<!-- generated:end -->

## Когда использовать

## Заметки
