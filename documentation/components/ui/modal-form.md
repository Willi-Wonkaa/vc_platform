# Форма в модалке

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | отправить форму без ухода со страницы |
| Поведение | `blog/static/blog/js/modal.js::bindModalForm` |
| Признак в шаблоне | `data-modal-form\b|_modal_form\.html` |

**Где используется** (28):

- `blog/application_cancel_form.html`
- `blog/category_form.html`
- `blog/event_sheet_bind.html`
- `blog/external_experience_form.html`
- `blog/legacy_migration_base.html`
- `blog/legacy_migration_group.html`
- `blog/legacy_migration_hub.html`
- `blog/letter_template_form.html`
- `blog/location_form.html`
- `blog/partials/_application_form_body.html`
- `blog/partials/_application_manual_form_body.html`
- `blog/partials/_captcha_confirm.html`
- `blog/partials/_const_form_body.html`
- `blog/partials/_event_form_body.html`
- `blog/partials/_event_group_form.html`
- `blog/partials/_event_sheet_import.html`
- `blog/partials/_event_shift_form_body.html`
- `blog/partials/_function_pool_form.html`
- `blog/partials/_modal_form.html`
- `blog/partials/_organization_form_body.html`
- `blog/partials/_organizer_form_body.html`
- `blog/partials/_pool_request_form.html`
- `blog/partials/_volunteer_wish_form.html`
- `blog/participation_form.html`
- `blog/perk_form.html`
- `blog/qr_grant_form.html`
- `blog/requirement_form.html`
- `blog/role_invitation_form.html`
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
