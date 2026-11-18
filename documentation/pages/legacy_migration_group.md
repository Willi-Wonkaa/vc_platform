# Миграция: мероприятие

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `legacy_migration_group` → `/settings/migration/events/<int:group_id>/` |
| Вьюха | `blog.views.legacy_migration.legacy_migration_group` (`blog/views/legacy_migration.py:146`) |
| Шаблоны | `blog/legacy_migration_group.html`<br>`blog/partials/_migration_job.html`<br>`blog/partials/_migration_preview.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md), [datepicker](../components/ui/datepicker.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `attach_fap` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`group_page` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`legacy_base_columns_qs` ([data_controller.legacy_migration](../components/py/data_controller.legacy_migration.md))<br>`save_mappings` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`set_column` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`start_columns` ([services.migration_jobs](../components/py/services.migration_jobs.md))<br>`unload_column` ([services.legacy_migration](../components/py/services.legacy_migration.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`legacy_migration`](legacy_migration.md), [`legacy_migration_base`](legacy_migration_base.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`legacy_migration`](legacy_migration.md), `legacy_migration_job`, [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

Загрузить участия из колонок старых баз в мероприятие и сопоставить значения с функциями.

## Что видит пользователь

«Колонки базы» (колонка, дата, людей, состояние, действия «Сохранить» / «Откатить»), «Загрузить все готовые (N)», «Пересечения по времени» (человек, смены), блок ФиП, «Сопоставление значений» (значение в базе, людей, функция, «Сохранить сопоставление»).

## Действия и куда они ведут

- «Загрузить все готовые» → фоновая загрузка колонок.
- «Откатить» → откат колонки; изменённые сотрудниками участия не откатываются («Не откачено N участий…»).
- Загрузка ФиП → «ФиП версии N применён.»; «Сохранить сопоставление» → «Сопоставление сохранено.»

## Бизнес-правила

- Только менеджер/техадмин.
- Удалённое мероприятие → предупреждение и возврат в [хаб](legacy_migration.md), колонки освобождаются.

## UX: известные проблемы и идеи

- Нет.
