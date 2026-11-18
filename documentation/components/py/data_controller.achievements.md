# `data_controller.achievements`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/achievements.py`

> Доступ к данным: система достижений (achievements.md).

| Публичное имя | Строка | Описание |
|---|---|---|
| `achievement_definitions_qs()` | 16 | Ленивый queryset шаблонов достижений (для отчётов/UI-раскладки). |
| `get_active_definitions()` | 21 | Активные шаблоны достижений (список), отсортированные по группе/порядку. |
| `get_definition_by_code(code)` | 26 |  |
| `create_definition()` | 30 | Завести шаблон достижения (в т.ч. курс, заводимый менеджером с платформы). |
| `upsert_definition()` | 37 | get_or_create/обновление шаблона по коду (для динамических достижений на объект |
| `delete_definition_by_code(code)` | 54 | Удалить шаблон достижения по коду (при удалении объекта справочника). Каскадом |
| `user_achievements_qs()` | 63 |  |
| `get_user_achievements(user)` | 67 | Все выданные достижения пользователя (со ссылкой на шаблон), свежие сверху. |
| `has_user_achievement(user, achievement, series_value)` | 76 | Есть ли у пользователя уже эта строка достижения (для идемпотентной выдачи). |
| `grant_achievement(user, achievement)` | 84 | Выдать достижение (одна строка). Уникальность (user, achievement, series_value) |
| `recompute_achievement_stat(achievement)` | 99 | Пересчитать агрегат holders_count/first/last по user_achievements (источник истины). |
| `get_achievement_stats_map()` | 121 | {achievement_id: holders_count} — для показа «сколько людей имеют» в UI. |
| `count_stats_denominator()` | 126 | Знаменатель для процента «у скольких людей есть» у ОБЩИХ достижений: число живых |
<!-- generated:end -->

## Когда использовать

## Заметки
