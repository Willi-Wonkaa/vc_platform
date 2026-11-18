# `services.pgas_pdf`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/pgas_pdf.py`

> Пайплайн генерации PDF справки ПГАС: .docx (с сохранённым оформлением) → LibreOffice конвертирует в PDF → PyMuPDF растрирует страницы в «картиночный» PDF (текст нельзя выделить/скопировать — каждая страница вставлена как изображение).

| Публичное имя | Строка | Описание |
|---|---|---|
| `docx_to_pdf_bytes(docx_bytes, timeout)` | 34 | .docx → PDF-байты через LibreOffice (`soffice --headless --convert-to pdf`). |
| `pdf_to_image_pdf(pdf_bytes, dpi)` | 64 | PDF → PDF, где каждая страница — растровое изображение исходной (текст не |
| `certificate_pdf_from_docx(docx_bytes)` | 87 | Полный пайплайн справки: docx → PDF (LibreOffice) → «картиночный» PDF-байты. |
| `soffice_available()` | 92 | Есть ли LibreOffice в системе (для дружелюбной ошибки вместо стектрейса). |
| `certificate_response(pdf_bytes, filename)` | 97 | Отдаёт PDF как вложение (скачивание). |
<!-- generated:end -->

## Когда использовать

## Заметки
