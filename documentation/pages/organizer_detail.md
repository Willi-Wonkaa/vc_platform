# Карточка организатора

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `organizer_detail` → `/organizers/<int:organizer_id>/` |
| Вьюха | `blog.views.organizations.organizer_detail` (`blog/views/organizations.py:146`) |
| Шаблоны | `blog/organizer_detail.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `organizations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`organization_detail`](organization_detail.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`organization_detail`](organization_detail.md), [`organizer_edit`](organizer_edit.md) |
<!-- generated:end -->

## Зачем страница

Всё о контактном лице: контакты, организации, позиции и история взаимодействия.

## Что видит пользователь

Имя, кнопка «Редактировать», блоки «Контакты», «Организации» (с «＋ Привязать организацию»), таблица «Мероприятия (контактное лицо)» (название, статус), «История взаимодействия» (записи с автором, свежие сверху).

## Действия и куда они ведут

- «Редактировать» → [правка организатора](organizer_edit.md).
- Организация → [карточка организации](organization_detail.md); мероприятие → [карточка позиции](event_detail.md).

## Бизнес-правила

- Только менеджер/техадмин.

## UX: известные проблемы и идеи

- Как добавляется запись в «Историю взаимодействия», по вьюхе не видно (не проверено).
