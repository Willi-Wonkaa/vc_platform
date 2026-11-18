# /settings/migration/bases/<int:base_id>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `legacy_migration_base` → `/settings/migration/bases/<int:base_id>/` |
| Вьюха | `blog.views.legacy_migration.legacy_migration_base` (`blog/views/legacy_migration.py:102`) |
| Шаблоны | `blog/legacy_migration_base.html`<br>`blog/partials/_migration_job.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [chip-select](../components/ui/chip-select.md), [datepicker](../components/ui/datepicker.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `base_overview` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`create_event_from_columns` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`legacy_base_columns_qs` ([data_controller.legacy_migration](../components/py/data_controller.legacy_migration.md))<br>`legacy_bases_qs` ([data_controller.legacy_migration](../components/py/data_controller.legacy_migration.md))<br>`map_columns_to_fap` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`set_column` ([services.legacy_migration](../components/py/services.legacy_migration.md))<br>`start_people` ([services.migration_jobs](../components/py/services.migration_jobs.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`legacy_migration`](legacy_migration.md) |
| Куда ведёт | [`legacy_migration`](legacy_migration.md), [`legacy_migration_group`](legacy_migration_group.md), `legacy_migration_job` |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
