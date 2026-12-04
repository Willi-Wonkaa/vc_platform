# Форма в модалке

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | отправить форму без ухода со страницы |
| Поведение | `blog/static/blog/js/modal.js::bindModalForm` |
| Признак в шаблоне | `data-modal-form\b|_modal_form\.html` |

**Где используется** (7):

- `blog/application_cancel_form.html`
- `blog/partials/_captcha_confirm.html`
- `blog/partials/_event_form_body.html`
- `blog/partials/_event_sheet_import.html`
- `blog/partials/_event_shift_form_body.html`
- `blog/partials/_modal_form.html`
- `blog/partials/_volunteer_wish_form.html`
<!-- generated:end -->

## Что это и как выглядит

Форма, которая отправляется AJAX-ом внутри [модалки](modal.md): ошибки валидации
перерисовываются в том же окне, успех закрывает окно и обновляет страницу или её часть.

## Как подключить (разметка)

Стандартный путь — партиал `blog/partials/_modal_form.html` (заголовок, поля, кнопки, ошибки).
Своя разметка — `<form data-modal-form method="post">` внутри содержимого модалки;
обработчик — `modal.js::bindModalForm`.

## Когда НЕ использовать

- Загрузка больших файлов с долгим ответом — обычная форма на странице с `data-disable-on-submit`.

## Подводные камни

- Контракт вьюхи для AJAX-запроса (`X-Requested-With: XMLHttpRequest`): при успехе — **JSON**
  `{"redirect": "<url>"}` (модалка закроется, страница мягко перейдёт по адресу), при ошибке —
  **HTML** формы с ошибками (перерисуется в том же окне). Так работает `modal.js::bindModalForm`.
