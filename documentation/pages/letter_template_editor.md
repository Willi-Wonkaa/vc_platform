# Редактор письма

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `letter_template_editor` → `/letters/templates/<int:template_id>/editor/` |
| Вьюха | `blog.views.letters.letter_template_editor` (`blog/views/letters.py:47`) |
| Шаблоны | `blog/letter_template_editor.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | — |
| Сервисы и данные | `ensure_builtin_fonts` ([services.letter_render](../components/py/services.letter_render.md))<br>`get_letter_fonts` ([data_controller.letters](../components/py/data_controller.letters.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | — |
| Куда ведёт | `letter_font_file`, `letter_font_upload`, `letter_template_background`, `letter_template_preview`, `letter_template_save_fields`, `letter_template_upload_bg`, [`settings`](settings.md) |
<!-- generated:end -->

## Зачем страница

Расставить поля (ФИО, часы, даты…) поверх PDF-фона благодарственного письма.

## Что видит пользователь

«Редактор письма: название». Без фона — «Шаг 1. Загрузите PDF-фон». С фоном — подложка первой страницы, кнопки добавления полей, «💾 Сохранить», панель «Свойства поля» (шрифт, размер…), «Удалить поле», «＋ Загрузить свой шрифт», «Заменить PDF-фон».

## Действия и куда они ведут

- «💾 Сохранить» → AJAX `letter_template_save_fields`.
- «Загрузить фон» / «Загрузить новый фон» → `letter_template_upload_bg`.
- «Загрузить» шрифт → загрузка пользовательского шрифта.

## Бизнес-правила

- Только менеджер/техадмин.
- Встроенные шрифты гарантируются при каждом открытии (`ensure_builtin_fonts`).
- Набор доступных полей — `letter_render.FIELD_KEYS`.

## UX: известные проблемы и идеи

- Нет предпросмотра письма с данными реального волонтёра на этой странице (не проверено).
