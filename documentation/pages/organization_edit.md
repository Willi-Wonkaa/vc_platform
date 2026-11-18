# Правка организации

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `organization_edit` → `/organizations/<int:org_id>/edit/` |
| Вьюха | `blog.views.organizations.organization_edit` (`blog/views/organizations.py:77`) |
| Шаблоны | `blog/organization_form.html`<br>`blog/partials/_organization_form_body.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | — |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`organization_detail`](organization_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Изменить данные организации и её контактных лиц.

## Что видит пользователь

Модалку «Редактировать: название» с той же формой, что при [создании](organization_create.md); кнопка «Сохранить».

## Действия и куда они ведут

- «Сохранить» → «Организация обновлена.», возврат на [карточку организации](organization_detail.md).

## Бизнес-правила

- Только менеджер/техадмин.

## UX: известные проблемы и идеи

- Нет.
