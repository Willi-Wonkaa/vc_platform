# `services.achievements`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/achievements.py`

> Движок системы достижений (achievements.md, этап «Ядро + auto-достижения»).

| Публичное имя | Строка | Описание |
|---|---|---|
| `tier_meta(tier)` | 61 | Метаданные уровня (name, css_class) по ключу tier. Неизвестный/пустой tier → |
| `ev_total_hours(user)` | 78 |  |
| `ev_total_events(user)` | 110 | Копилка забегов: разные мероприятия (забеги), а не позиции и не смены. |
| `ev_shifts_total(user)` | 115 |  |
| `ev_race_streak(user)` | 128 | Самая длинная серия забегов подряд (по календарю забегов) без пропуска. |
| `ev_years_active(user)` | 138 |  |
| `ev_season_hours(user)` | 142 |  |
| `ev_season_events(user)` | 146 |  |
| `ev_categories_diversity(user)` | 150 |  |
| `ev_organizations_diversity(user)` | 159 |  |
| `ev_locations_diversity(user)` | 168 |  |
| `ev_org_loyalty(user)` | 177 | Максимум мероприятий с ОДНОЙ организацией (обратная разнообразию лояльность). |
| `ev_team_lead_events(user)` | 189 | Сколько забегов человек вёл тим-лидером (назначение на любую позицию забега). |
| `ev_team_lead_shifts(user)` | 196 | Смены с явкой, где человек был тим-лидером (назначение или роль «Тим-лидер»). |
| `ev_feedbacks(user)` | 204 |  |
| `ev_applications(user)` | 208 |  |
| `ev_people_helped(user)` | 212 | Сумма people_helped мероприятий, где волонтёр был (причастность к помощи). |
| `ev_registered(user)` | 222 |  |
| `ev_first_event(user)` | 226 |  |
| `ev_first_application(user)` | 230 |  |
| `ev_first_feedback(user)` | 234 |  |
| `ev_first_team_lead(user)` | 238 |  |
| `ev_profile_complete(user)` | 242 |  |
| `ev_verified(user)` | 247 |  |
| `ev_full_course(user)` | 254 | «Вся трасса»: был на старте, на дистанции и на финише (категории забегов). |
| `ev_early_bird(user)` | 261 | Смена, начавшаяся до 7 утра (подготовка старта). |
| `ev_double_shift(user)` | 268 | Две смены с явкой в один день одного забега. |
| `ev_all_days(user)` | 275 | Многодневный забег (2+ дня) — был на каждом его дне. |
| `ev_reliable(user)` | 289 | 10+ смен с явкой и ни одной неявки без причины. |
| `ev_response_30min(user)` | 322 |  |
| `ev_response_5min(user)` | 326 |  |
| `ev_response_1min(user)` | 330 |  |
| `ev_category_count(user, category_id)` | 378 | Сколько РАЗНЫХ меро данной категории посетил волонтёр (series по категории). |
| `ev_organization_count(user, organization_id)` | 387 | Сколько РАЗНЫХ меро данной организации посетил волонтёр (series по организации). |
| `ev_race(user, group_id)` | 396 | Точечное «был на этом забеге» (одной смены достаточно, роль не важна). |
| `progress_for(user, definition)` | 409 | Текущий прогресс пользователя по auto-достижению (int для series, bool для single). |
| `recalc_user_achievements(user)` | 425 | Пересчитать и доначислить auto-достижения пользователя. Возвращает список |
| `category_achievement_defaults(name)` | 483 |  |
| `ensure_category_achievement(category)` | 493 | Series-достижение под категорию забегов (идемпотентно). Функциям ФиП |
| `race_achievement_defaults(title)` | 503 |  |
| `ensure_race_achievement(group)` | 513 | Точечное достижение «был на этом забеге» — по одному на мероприятие (EventGroup). |
| `ensure_organization_achievement(organization)` | 520 |  |
| `remove_dynamic_achievement(code)` | 535 | Удалить динамическое достижение по коду (при удалении объекта). Каскадом уйдут |
| `grant_event_participants(event)` | 541 | Завершение позиции: участникам и тим-лидерам — пересчёт достижений (в т.ч. |
| `grant_all_achievements(user)` | 564 | Выдать пользователю ВСЕ достижения из справочника (для техаккаунта-витрины): |
| `sync_all_achievements_account()` | 588 | Синхронизировать техаккаунт-витрину `all_achivments`: если он существует — |
| `current_season_label()` | 608 | Человекочитаемый период текущего сезона ПГАС: «сен 2025 — фев 2026» (месяц |
| `build_profile_achievements(user)` | 624 | Данные для страницы «Мои достижения». |
<!-- generated:end -->

## Когда использовать

## Заметки
