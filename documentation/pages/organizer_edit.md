# Правка организатора

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `organizer_edit` → `/organizers/<int:organizer_id>/edit/` |
| Вьюха | `blog.views.organizations.organizer_edit` (`blog/views/organizations.py:129`) |
| Шаблоны | `blog/organizer_form.html`<br>`blog/partials/_organizer_form_body.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | — |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`organizer_detail`](organizer_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Изменить контакты организатора и его организации.

## Что видит пользователь

Модалку «Редактировать: имя фамилия» с формой как при [создании](organizer_create.md); кнопка «Сохранить».

## Действия и куда они ведут

- «Сохранить» → «Организатор обновлён.», возврат на [карточку организатора](organizer_detail.md).

## Бизнес-правила

- Только менеджер/техадмин.

## UX: известные проблемы и идеи

- Нет.
