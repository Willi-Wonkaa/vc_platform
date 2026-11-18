# `data_controller.letters`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/letters.py`

> Доступ к данным: шаблоны благодарственных писем и шрифты для них (конструктор писем, letter-templates.md).

| Публичное имя | Строка | Описание |
|---|---|---|
| `letter_templates_qs()` | 16 | Ленивый queryset шаблонов писем (для настроек/выбора в форме меро). |
| `get_letter_template_by_id(template_id)` | 21 |  |
| `create_letter_template(title, actor_user)` | 25 |  |
| `set_letter_background(template, pdf_bytes, filename, width_pt, height_pt, actor_user)` | 31 | Загружает/заменяет PDF-фон шаблона и сохраняет размеры страницы-эталона. |
| `set_letter_fields(template, fields, actor_user)` | 48 | Сохраняет конфигурацию полей-заглушек (координаты/шрифт/кегль/цвет). |
| `update_letter_template_title(template, title, actor_user)` | 58 |  |
| `delete_letter_template(template, actor_user)` | 67 |  |
| `letter_fonts_qs()` | 75 |  |
| `get_letter_fonts()` | 79 |  |
| `get_letter_font_by_id(font_id)` | 83 |  |
| `get_letter_font_by_name(name)` | 87 |  |
| `create_letter_font(name, data, filename, is_builtin, actor_user)` | 91 |  |
| `delete_letter_font(font, actor_user)` | 101 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
