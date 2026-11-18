# /applications/<int:application_id>/cancel/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_cancel` → `/applications/<int:application_id>/cancel/` |
| Вьюха | `blog.views.applications.application_cancel` (`blog/views/applications.py:215`) |
| Шаблоны | `blog/application_cancel_form.html` |
| Доступ | `login_required`, `can_cancel_application` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ⛔ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `application_shift_list` ([services.applications](../components/py/services.applications.md))<br>`can_cancel_application` ([services.applications](../components/py/services.applications.md))<br>`cancel_application` ([services.applications](../components/py/services.applications.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`application_create`](application_create.md), [`application_edit`](application_edit.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
