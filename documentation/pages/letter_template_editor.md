# /letters/templates/<int:template_id>/editor/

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

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
