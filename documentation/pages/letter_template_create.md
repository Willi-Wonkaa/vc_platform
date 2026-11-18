# Новый шаблон письма

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `letter_template_create` → `/letters/templates/new/` |
| Вьюха | `blog.views.letters.letter_template_create` (`blog/views/letters.py:27`) |
| Шаблоны | `blog/letter_template_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `create_letter_template` ([data_controller.letters](../components/py/data_controller.letters.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | — |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Создать шаблон благодарственного письма: название и PDF-фон.

## Что видит пользователь

Модалку «Новый шаблон письма»: название и (по желанию) PDF-фон; кнопка «Создать».

## Действия и куда они ведут

- «Создать» → «Шаблон письма создан. Разместите поля поверх фона.», переход в [редактор](letter_template_editor.md).

## Бизнес-правила

- Только менеджер/техадмин.
- Шаблон назначается позиции или мероприятию; письмо волонтёру — [просмотр письма](letter_view.md).

## UX: известные проблемы и идеи

- Нет.
