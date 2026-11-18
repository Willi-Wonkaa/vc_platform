# `services.stats`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/stats.py`

> Пересчёт кэш-агрегатов пользователя и churn (db.md, бизнес-правила 1, 9).

| Публичное имя | Строка | Описание |
|---|---|---|
| `log_churn_change(user, reason, delta)` | 18 | Записать изменение churn_score в журнал (ChurnLog). Вызывается ВСЕМИ точками, |
| `current_season()` | 35 |  |
| `recalc_user_aggregates(user)` | 53 | Пересчитывает часы, мероприятия и смены (всего / за сезон) по participations.status='attended'. |
| `apply_churn_no_show(user)` | 92 | +churn_no_show_penalty за неявку без предупреждения (правило 9). |
| `apply_churn_activity_decay(user)` | 106 | Списание за активность: -churn_activity_base / e^(N меро за последний месяц + 1). |
| `is_pgas_star(user)` | 134 |  |
| `recruit_status_for_shift(shift)` | 139 | closed, когда approved >= recruit_close_ratio * volunteer_needed смены (правило 10). |
| `close_season(season)` | 153 | Закрытие сезона (правила 9/11): снимок ненулевого churn в churn_history, |
| `ensure_calendar_season()` | 187 | Сезон = календарный год. Зовётся раз в минуту циклом бота (tg_bot/notifier.py). |
<!-- generated:end -->

## Когда использовать

## Заметки
