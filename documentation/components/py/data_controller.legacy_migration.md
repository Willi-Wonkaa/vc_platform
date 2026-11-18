# `data_controller.legacy_migration`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/legacy_migration.py`

> Тонкий CRUD поэтапной миграции старых баз, версий ФиП, пула позиций и расхождений анкет. Бизнес-правила — в blog/services/legacy_migration.py и profile_conflicts.py; здесь только запись и аудит в канал vc.db.

| Публичное имя | Строка | Описание |
|---|---|---|
| `position_templates_qs()` | 16 |  |
| `ensure_position_template(category, name, operator)` | 20 |  |
| `delete_position_template(template, operator)` | 27 |  |
| `legacy_bases_qs()` | 34 |  |
| `legacy_base_columns_qs()` | 38 |  |
| `legacy_base_people_qs()` | 42 |  |
| `create_legacy_base()` | 46 |  |
| `create_legacy_base_column(base)` | 53 |  |
| `save_legacy_column(column, operator)` | 58 |  |
| `release_legacy_column(column, operator)` | 66 | Колонка из удалённого мероприятия снова свободна: без мероприятия, ФиП и загрузки |
| `release_group_migration(group_id, operator)` | 73 | Перед окончательным удалением мероприятия: колонки баз — свободны, ФиП — снова в |
| `mark_base_people_loaded(base, operator)` | 83 |  |
| `record_legacy_base_person(base, row_number, user)` | 89 |  |
| `fap_documents_qs()` | 98 |  |
| `create_fap_document(group)` | 102 |  |
| `create_library_fap()` | 111 |  |
| `attach_fap_document(document, group, warnings, operator)` | 118 | Привязать документ к мероприятию: следующая версия в мероприятии, применён. |
| `save_fap_plan(document, plan, title)` | 131 | Разобранный план для ФиП, загруженного до появления библиотеки. |
| `mark_fap_applied(document, warnings, operator)` | 139 |  |
| `legacy_value_mappings_qs()` | 148 |  |
| `save_value_mapping(group, value_key, raw_value)` | 152 |  |
| `legacy_loaded_cells_qs()` | 167 |  |
| `record_loaded_cell(column, user, value_key)` | 171 |  |
| `delete_loaded_cell(cell, operator)` | 180 |  |
| `set_participation_hours(participation, hours, operator)` | 185 |  |
| `delete_legacy_participation(participation, operator)` | 191 |  |
| `unlink_legacy_application_shift(application, shift, operator)` | 196 | Снять смену с заявки миграции; пустую заявку удалить целиком. |
| `ensure_event_team_lead(event, user, operator)` | 206 |  |
| `delete_event_staff(staff, operator)` | 213 |  |
| `create_unknown_time_shift(event, day, at, operator)` | 218 | Смена позиции без ФиП: время неизвестно (границы равны), набор закрыт. |
| `profile_conflicts_qs()` | 227 |  |
| `create_profile_conflict(user, field, current_value, proposed_value, source)` | 231 |  |
| `resolve_profile_conflict(conflict, chosen_value)` | 240 |  |
| `update_user_profile_fields(user, fields, operator, reason)` | 247 |  |
| `migration_jobs_qs()` | 257 |  |
| `create_migration_job()` | 261 |  |
| `save_migration_job(job)` | 268 | Прогресс/статус задачи; updated_at — сердцебиение (зависшая задача видна). |
| `delete_users_created_by_job(user_ids, operator)` | 278 | Отмена загрузки людей: удалить только аккаунты, созданные этой задачей |
| `delete_legacy_base_rows(base, row_numbers, operator)` | 288 |  |
| `delete_job_profile_notes(user_ids, since, source, operator)` | 294 | Расхождения и заметки сотрудникам, созданные отменённой задачей. |
<!-- generated:end -->

## Когда использовать

## Заметки
