# `services.letter_render`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/letter_render.py`

> Рендер благодарственных писем поверх PDF-фона (letter-templates.md).

| Публичное имя | Строка | Описание |
|---|---|---|
| `ensure_builtin_fonts()` | 77 | Досоздаёт встроенные шрифты в таблице letter_fonts, если их ещё нет (ленивая |
| `event_date_label(first_day, last_day)` | 104 | Подпись даты мероприятия. Одна дата — «12 марта 2025». Диапазон (многодневное |
| `letter_context(user, event, hours, first_day, last_day)` | 120 | Значения полей-заглушек для реального письма. Если дни/часы не переданы — |
| `demo_context()` | 150 | Демо-значения для превью в редакторе (реальных данных ещё нет). |
| `render_letter_pdf(template, ctx)` | 214 | Готовое письмо как PDF-байты (одна страница) — для скачивания/печати. |
| `render_letter_png(template, ctx, dpi)` | 223 | Готовое письмо как PNG — для просмотра «картинкой» в модалке (как фото в ленте), |
| `background_page_png(template, dpi)` | 303 | Первая страница PDF-фона как PNG — подложка редактора (без штамповки полей). |
| `read_pdf_page_size(pdf_bytes)` | 314 | (width_pt, height_pt) первой страницы загруженного PDF — сохраняем в шаблон |
<!-- generated:end -->

## Когда использовать

## Заметки
