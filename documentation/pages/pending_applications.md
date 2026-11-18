# /applications/pending/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `pending_applications` → `/applications/pending/` |
| Вьюха | `blog.views.applications.pending_applications` (`blog/views/applications.py:560`) |
| Шаблоны | `blog/pending_applications.html`<br>`blog/partials/_appearance_icon.html`<br>`blog/partials/_table_search.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md) |
| Сервисы и данные | `applications_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Заявки и участники»<br>[CJM — Тим-лидер](../journeys/team-leader-web.html) — «Заявки на рассмотрении» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`import_preview`](import_preview.md) |
| Куда ведёт | [`application_manual_create`](application_manual_create.md), `application_process`, [`application_process_all`](application_process_all.md), [`event_detail`](event_detail.md), [`import_preview`](import_preview.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
