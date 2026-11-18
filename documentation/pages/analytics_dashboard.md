# Техническая аналитика

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `analytics_dashboard` → `/analytics/` |
| Вьюха | `blog.views.analytics.analytics_dashboard` (`blog/views/analytics.py:90`) |
| Шаблоны | `blog/analytics_dashboard.html` |
| Доступ | `tech_admin_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [datepicker](../components/ui/datepicker.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | — |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`tech_special`](tech_special.md) |
| Куда ведёт | `analytics_clicks_data`, `analytics_downtime_add`, `analytics_downtimes_data`, `analytics_duration_data`, `analytics_journey_data`, `analytics_journey_person`, `analytics_journey_refresh`, `analytics_load_data`, `analytics_log_download`, `analytics_online_data`, `analytics_top_bot_commands_data`, `analytics_top_pages_data` |
<!-- generated:end -->

## Зачем страница

Техническая аналитика для техадмина: онлайн, клики, скорость страниц, простои, логи.

## Что видит пользователь

«Техническая аналитика»: графики «Онлайн на сайте (веб)» и «Онлайн в Telegram-боте»; «Простои системы» (тип, начало, конец, комментарий, «Добавить запись»); период «Сутки / Неделя / Месяц», «Применить»; «Клики по кнопкам — веб», «Клики по кнопкам/командам — Telegram-бот», «Время загрузки страниц», «Время на странице», «Топ страниц сайта», «Топ команд/кнопок бота»; «Граф путей» (фильтры «Роль» и «Площадка» — множественный выбор, по умолчанию волонтёр + сайт; период; «Показать»; «Пересчитать новые логи»; «Путь конкретного человека»); «Логи» (web.log, bot.log, db.log).

## Действия и куда они ведут

- Графики подгружаются JSON-эндпоинтами `analytics_*_data` по выбранному периоду.
- «Добавить запись» — регистрация простоя системы.
- «Пересчитать новые логи» — POST `analytics_journey_refresh`; граф и путь человека — JSON `analytics_journey_data`/`analytics_journey_person` (REQ-STAT-002).

## Бизнес-правила

- Только техадмин (`tech_admin_required`).
- Онлайн — за последние минуты (до суток); клики — отдельно для веба и бота.

## UX: известные проблемы и идеи

- Нет.
