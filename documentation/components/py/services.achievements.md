# `services.achievements`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/achievements.py`

> Движок системы достижений (achievements.md, этап «Ядро + auto-достижения»).

| Публичное имя | Строка | Описание |
|---|---|---|
| `tier_meta(tier)` | 61 | Метаданные уровня (name, css_class) по ключу tier. Неизвестный/пустой tier → |
| `ev_total_hours(user)` | 78 |  |
| `ev_total_events(user)` | 115 | Копилка забегов: разные мероприятия (забеги), а не позиции и не смены. |
| `ev_shifts_total(user)` | 120 |  |
| `ev_race_streak(user)` | 133 | Самая длинная серия забегов подряд (по календарю забегов) без пропуска. |
| `ev_years_active(user)` | 143 |  |
| `ev_season_hours(user)` | 147 |  |
| `ev_season_events(user)` | 151 |  |
| `ev_categories_diversity(user)` | 155 |  |
| `ev_organizations_diversity(user)` | 164 |  |
| `ev_locations_diversity(user)` | 173 |  |
| `ev_org_loyalty(user)` | 182 | Максимум мероприятий с ОДНОЙ организацией (обратная разнообразию лояльность). |
| `ev_team_lead_events(user)` | 192 | Сколько забегов человек вёл тим-лидером (назначение на любую позицию забега). |
| `ev_team_lead_shifts(user)` | 199 | Смены с явкой, где человек был тим-лидером (назначение или роль «Тим-лидер»). |
| `ev_feedbacks(user)` | 207 |  |
| `ev_applications(user)` | 211 |  |
| `ev_people_helped(user)` | 215 | Сумма people_helped мероприятий, где волонтёр был (причастность к помощи). |
| `ev_registered(user)` | 225 |  |
| `ev_first_event(user)` | 229 |  |
| `ev_first_application(user)` | 233 |  |
| `ev_first_feedback(user)` | 237 |  |
| `ev_first_team_lead(user)` | 241 |  |
| `ev_profile_complete(user)` | 245 |  |
| `ev_verified(user)` | 250 |  |
| `ev_full_course(user)` | 257 | «Вся трасса»: был на старте, на дистанции и на финише (категории забегов). |
| `ev_early_bird(user)` | 264 | Смена, начавшаяся до 7 утра (подготовка старта). |
| `ev_double_shift(user)` | 271 | Две смены с явкой в один день одного забега. |
| `ev_all_days(user)` | 278 | Многодневный забег (2+ дня) — был на каждом его дне. |
| `ev_reliable(user)` | 292 | 10+ смен с явкой и ни одной неявки без причины. |
| `ev_response_30min(user)` | 325 |  |
| `ev_response_5min(user)` | 329 |  |
| `ev_response_1min(user)` | 333 |  |
| `ev_category_count(user, category_id)` | 381 | Сколько РАЗНЫХ забегов данной категории посетил волонтёр (series по категории). |
| `ev_organization_count(user, organization_id)` | 386 | Сколько РАЗНЫХ забегов данной организации посетил волонтёр (series по организации). |
| `ev_race(user, group_id)` | 391 | Точечное «был на этом забеге» (одной смены достаточно, роль не важна). |
| `progress_for(user, definition)` | 404 | Текущий прогресс пользователя по auto-достижению (int для series, bool для single). |
| `recalc_user_achievements(user)` | 420 | Пересчитать и доначислить auto-достижения пользователя. Возвращает список |
| `category_achievement_defaults(name)` | 478 |  |
| `ensure_category_achievement(category)` | 488 | Series-достижение под категорию забегов (идемпотентно). Функциям ФиП |
| `race_achievement_defaults(title)` | 498 |  |
| `ensure_race_achievement(group)` | 508 | Точечное достижение «был на этом забеге» — по одному на мероприятие (EventGroup). |
| `ensure_organization_achievement(organization)` | 515 |  |
| `remove_dynamic_achievement(code)` | 530 | Удалить динамическое достижение по коду (при удалении объекта). Каскадом уйдут |
| `grant_event_participants(event)` | 536 | Завершение позиции: участникам и тим-лидерам — пересчёт достижений (в т.ч. |
| `grant_all_achievements(user)` | 559 | Выдать пользователю ВСЕ достижения из справочника (для техаккаунта-витрины): |
| `sync_all_achievements_account()` | 583 | Синхронизировать техаккаунт-витрину `all_achivments`: если он существует — |
| `current_season_label()` | 603 | Человекочитаемый период текущего сезона ПГАС: «сен 2025 — фев 2026» (месяц |
| `build_profile_achievements(user)` | 619 | Данные для страницы «Мои достижения». |
| `earned_achievements_count(user)` | 745 | Сколько достижений у человека — ровно как на странице «Мои достижения» (REQ-ACH-002). |
<!-- generated:end -->

## Когда использовать

## Заметки
