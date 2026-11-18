# `services.reports`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/reports.py`

> Отчёт за период и вспомогательная аналитика (ERP-дашборд «Отчёты»).

| Публичное имя | Строка | Описание |
|---|---|---|
| `events_pool(date_from, date_to, status_mode, exclude_ids)` | 29 | Пул мероприятий для выбора охвата: все меро, у которых есть смена в диапазоне |
| `period_report(date_from, date_to, prev_from, prev_to, event_ids)` | 72 |  |
| `models_f(name)` | 242 | Мелкий хелпер, чтобы values(name=...) читался как алиас, а не голая строка. |
| `period_report_basic(date_from, date_to)` | 279 | Облегчённая версия для сравнения с предыдущим периодом (без рекурсии). |
| `previous_period_range(date_from, date_to, mode)` | 297 | Диапазон «прошлого периода» для блока сравнения — два режима переключателя |
| `weekly_dynamics(date_from, date_to, event_ids)` | 316 | Динамика по неделям — оставлена для генераторов DOCX/Excel (финальный вид |
| `dynamics(date_from, date_to, event_ids)` | 347 | Адаптивная динамика активности для экранного дашборда (график 3). |
| `recruitment_efficiency(date_from, date_to, event_ids)` | 398 | % закрытия слотов по каждой СМЕНЕ (не только по меро в целом) — reports_template.md |
| `volunteers_table(date_from, date_to, event_ids)` | 565 | Таблица «Волонтёры» ERP-раздела: по каждому пришедшему в охват волонтёру — |
| `events_table(date_from, date_to, event_ids)` | 581 | Таблица «Мероприятия» ERP-раздела: по каждому меро охвата — название, статус, |
| `team_leaders_table(date_from, date_to, event_ids)` | 710 |  |
| `managers_table(date_from, date_to, event_ids)` | 714 |  |
| `applications_table(date_from, date_to, event_ids)` | 735 | Таблица «Заявки» ERP-раздела: все заявки мероприятий охвата (перенос из БД) + |
| `staff_load(date_from, date_to, event_ids)` | 774 | Нагрузка персонала: меро/заявки на менеджера и тим-лидера за охват — |
| `application_timing(date_from, date_to, event_ids, bucket_hours)` | 820 | Тайминг заявок относительно публикации меро — reports_template.md §1B блок 8. |
| `post_publication_timing(date_from, date_to, event_ids)` | 872 | Время публикации постов по часам суток / дням недели (reports.md, график). |
<!-- generated:end -->

## Когда использовать

## Заметки
