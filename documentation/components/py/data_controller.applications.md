# `data_controller.applications`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/applications.py`

> Доступ к данным: заявки, привязка смен, участия (явка), запросы фидбека.

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_application(event, first_name, last_name, user, middle_name, telegram_username, phone, functions, shifts, role_in_event, user_status, submitted_at, status, auto_reject_reason)` | 18 |  |
| `set_application_shifts(application, shifts)` | 57 | Привязывает заявку к выбранным сменам меро (M2M `selected_shifts`, чипы на |
| `get_applications(status_filter, applicant_name, event_id)` | 70 |  |
| `count_applications(status_filter)` | 85 | Число заявок (опц. по статусу) — для сводок дашборда. Вынесено в контроллер, |
| `count_events_with_open_recruitment()` | 94 | Число мероприятий, у которых хотя бы одна смена с открытым набором. |
| `get_user_active_applications(user_id)` | 99 | Активные заявки волонтёра — только new/approved (tg-bot.md §4.4), и только на |
| `get_user_application_for_event(user_id, event_id)` | 113 |  |
| `get_application_by_id(application_id)` | 122 | Заявка по id или None. `with_event=True` — с предзагрузкой event (обязательно, |
| `get_own_application(user_id, application_id)` | 143 | Заявка по id, только если принадлежит указанному пользователю (защита от подделки |
| `get_shift_by_id(shift_id, event_id)` | 151 | Смена по id (опц. в рамках конкретного меро) или None. |
| `get_shifts_by_ids(shift_ids, event)` | 159 | Список смен по набору id (опц. в рамках меро). |
| `get_participation_by_id(participation_id)` | 167 |  |
| `create_application_change_log(event, application, kind, text)` | 171 | Запись в ленту изменений заявок меро (повторный импорт/правка через бота). |
| `update_application_status(application, status, assigned_by)` | 181 |  |
| `ensure_shift_decision(application, shift, default_status)` | 196 | Гарантирует наличие ApplicationShiftDecision для (заявка, смена). Возвращает |
| `set_shift_decision(application, shift, status, assigned_by)` | 204 | Проставляет решение по (заявка, смена) — update_or_create со статусом и меткой |
| `find_matching_user(telegram_username, phone, first_name, last_name)` | 213 | Матчинг заявки с профилем (db.md, правило 5): telegram_username → phone → ФИО. |
| `get_or_create_participation(user, event_day, defaults)` | 232 | get_or_create участия (user, смена). `defaults` — начальные поля при создании |
| `delete_participations(user, event_days)` | 240 | Удаляет участия пользователя по одной смене или списку смен. Возвращает число |
| `create_participation(user, event_day, status, hours, full_shift)` | 253 |  |
| `get_participations(status_filter, volunteer_name, event_id)` | 265 |  |
| `get_participations_pending_feedback(before)` | 280 | Присутствовавшие участники завершённых дней меро старше `before`, кому ещё |
| `mark_feedback_requested(participation)` | 290 |  |
| `update_participation_status(participation, status, hours, full_shift, actor_user)` | 295 | `actor_user` — кто проставляет явку (тим-лидер/менеджер), для аудита в db.log. |
| `mark_dobro_ru_logged(participation, logged_by)` | 321 | Ручная простановка часов на Добро.ру по участию волонтёра (db.md, правило 7e). |
| `unnotified_reserve_decisions(shift)` | 330 | Резерв смены (решение «rejected»), кому ещё не сообщали о листе ожидания. |
| `mark_reserve_notified(decision, when, operator)` | 336 |  |
| `remove_application_shift(application, shift, operator)` | 341 | Убрать смену из заявки (частичная отмена волонтёром): выбор смены и решение по ней. |
| `user_overlapping_decisions(user_id, start, end, exclude_decision_id)` | 350 | Активные решения человека (заявка не отменена) на смены, пересекающиеся с [start, end). |
| `set_auto_reserved(decision, by_decision, operator)` | 361 |  |
| `release_auto_reserved_by(decision, operator)` | 367 |  |
| `set_shift_chat_link(shift, url, operator)` | 376 | Ссылка на чат смены (пусто — снять: волонтёрам уйдёт общий чат меро). |
| `approved_shift_decisions(shift)` | 384 | Одобренные решения по смене с живым волонтёром (для досылки чата смены). |
| `update_shift_decision_fields(decision)` | 391 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
