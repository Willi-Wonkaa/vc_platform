# `services.analytics`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/analytics.py`

> Агрегация событий активности (analytics_*) для дашборда аналитики.

| Публичное имя | Строка | Описание |
|---|---|---|
| `online_series_web(minutes)` | 98 | Уникальные веб-сессии с heartbeat в каждом минутном бакете за последние `minutes`. |
| `online_series_bot(minutes)` | 107 | Уникальные пользователи с пингом в каждом минутном бакете за последние `minutes`. |
| `click_distribution(source, role, date_from, date_to, limit)` | 146 | Клики по кнопкам/командам за период, с опциональным фильтром источника/роли. |
| `page_load_stats(date_from, date_to, limit)` | 182 | Boxplot-статистика (min/q1/median/q3/max) времени ответа сервера по view_name. |
| `page_duration_histogram(date_from, date_to)` | 215 | Логарифмические бакеты времени, проведённого на странице (секунды): 0-1с, 1-2с, 2-4с, ... |
| `top_pages(date_from, date_to, limit)` | 239 | Топ страниц (веб) по числу просмотров за период — «что смотрят чаще всего». |
| `top_bot_commands(date_from, date_to, limit)` | 255 | Топ команд/кнопок бота по числу кликов за период — только реально встретившиеся |
<!-- generated:end -->

## Когда использовать

## Заметки
