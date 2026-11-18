# /applications/import/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `import_preview` → `/applications/import/` |
| Вьюха | `blog.views.applications.import_preview` (`blog/views/applications.py:472`) |
| Шаблоны | `blog/import_form.html`<br>`blog/import_preview.html`<br>`blog/import_mismatch_confirm.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `get_event_by_id` ([data_controller.events](../components/py/data_controller.events.md))<br>`parse_excel` ([services.import_applications](../components/py/services.import_applications.md))<br>`refresh_missing_events` ([services.import_applications](../components/py/services.import_applications.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Excel-импорт»<br>[CJM — Менеджер](../journeys/manager-web.html) — «Excel-импорт» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_detail`](event_detail.md), [`pending_applications`](pending_applications.md) |
| Куда ведёт | [`event_create`](event_create.md), [`event_detail`](event_detail.md), `import_commit`, [`pending_applications`](pending_applications.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
