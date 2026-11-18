# Модальное окно / bottom-sheet

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | открыть карточку, форму или подтверждение поверх страницы |
| Поведение | `blog/static/blog/js/modal.js::openModal` |
| Признак в шаблоне | `data-modal\b(?!-)` |

**Где используется** (27):

- `blog/dashboard.html`
- `blog/event_detail.html`
- `blog/event_list.html`
- `blog/event_sheet.html`
- `blog/import_preview.html`
- `blog/organization_detail.html`
- `blog/organizer_detail.html`
- `blog/partials/_appearance_launcher.html`
- `blog/partials/_application_form_body.html`
- `blog/partials/_experience_block.html`
- `blog/partials/_settings_categories.html`
- `blog/partials/_settings_constants.html`
- `blog/partials/_settings_letters.html`
- `blog/partials/_settings_locations.html`
- `blog/partials/_settings_organizations.html`
- `blog/partials/_settings_organizers.html`
- `blog/partials/_settings_perks.html`
- `blog/partials/_settings_requirements.html`
- `blog/partials/_volunteer_wishes_table.html`
- `blog/pending_applications.html`
- `blog/position_list.html`
- `blog/profile_manage.html`
- `blog/profile_self.html`
- `blog/public_event_detail.html`
- `blog/qr_scanner.html`
- `blog/role_invitations.html`
- `blog/volunteer_wishes.html`
<!-- generated:end -->

## Что это и как выглядит

AJAX-модалка (на телефоне — bottom-sheet): содержимое подгружается по ссылке и показывается
поверх страницы. Внутри работает вся обычная инициализация (`initPageContent`).

## Как подключить (разметка)

Любая ссылка с `data-modal` открывает свой `href` в модалке:

```django
<a href="{% url 'application_create' %}" class="btn secondary"
   data-modal data-modal-title="Подать заявку на мероприятие">Подать заявку</a>
```

- `data-modal-title` — заголовок окна (иначе — текст ссылки).
- Из JS: `openModal(html, title)` / `loadModal(url, title)` / `closeModal()`.
- Вьюха отдаёт тот же шаблон, что и для полной страницы; модалка берёт из ответа контент.

## Когда НЕ использовать

- Длинные многошаговые сценарии и страницы, на которые нужна прямая ссылка, — делай отдельной страницей.

## Подводные камни

- Перед закрытием отправляется отменяемое событие `modal:before-close`, после — `modal:closed`
  (так QR-сканер дожидается сохранения черновика). Не закрывай модалку в обход `closeModal`.
- Формы внутри — через [modal-form](modal-form.md), иначе отправка уведёт со страницы.
