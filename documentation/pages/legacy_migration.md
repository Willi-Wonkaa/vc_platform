# Миграция старой базы

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `legacy_migration` → `/settings/migration/` |
| Вьюха | `blog.views.legacy_migration.legacy_migration` (`blog/views/legacy_migration.py:81`) |
| Шаблоны | `blog/legacy_migration_hub.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `hub_overview` ([services.legacy_migration](../components/py/services.legacy_migration.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`legacy_migration_base`](legacy_migration_base.md), [`legacy_migration_group`](legacy_migration_group.md) |
| Куда ведёт | [`legacy_migration_base`](legacy_migration_base.md), [`legacy_migration_group`](legacy_migration_group.md), [`settings`](settings.md) |
<!-- generated:end -->

## Зачем страница

Хаб переноса старых баз волонтёров (Excel по годам) и документов ФиП в платформу.

## Что видит пользователь

«Миграция старой базы», «Как идёт миграция», таблица «Базы» (база, люди, колонки, не загружено), «Библиотека ФиП» (ФиП, дни, позиций, мероприятие, предупреждения), «Мероприятия из баз» (мероприятие, ФиП, колонки, не загружено); формы загрузки базы (с годом) и ФиП.

## Действия и куда они ведут

- Загрузка базы → [страница базы](legacy_migration_base.md).
- Загрузка ФиП → библиотека (якорь `#fap-library`).
- Мероприятие → [миграция мероприятия](legacy_migration_group.md).

## Бизнес-правила

- Только менеджер/техадмин; ответы без кэша.

## UX: известные проблемы и идеи

- Нет.
