# /settings/migration/events/<int:group_id>/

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

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
