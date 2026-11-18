# /organizations/<int:org_id>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `organization_detail` → `/organizations/<int:org_id>/` |
| Вьюха | `blog.views.organizations.organization_detail` (`blog/views/organizations.py:94`) |
| Шаблоны | `blog/organization_detail.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `organizers_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`organizer_detail`](organizer_detail.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`organization_edit`](organization_edit.md), [`organizer_detail`](organizer_detail.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
