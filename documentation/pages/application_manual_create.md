# Ручное добавление заявок

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_manual_create` → `/applications/manual-create/` |
| Вьюха | `blog.views.applications.application_manual_create` (`blog/views/applications.py:135`) |
| Шаблоны | `blog/application_manual_form.html`<br>`blog/partials/_application_manual_form_body.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal-form](../components/ui/modal-form.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `create_manual_application` ([services.applications](../components/py/services.applications.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`get_event_by_id` ([data_controller.events](../components/py/data_controller.events.md))<br>`users_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_detail`](event_detail.md), [`pending_applications`](pending_applications.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Ручное добавление заявок: менеджер записывает сразу нескольких волонтёров на одну позицию
(например, договорились в чате).

## Что видит пользователь

Модалку «Добавить волонтёров на „позиция“» (с карточки позиции — позиция зафиксирована) или
«Добавить заявки волонтёров» (из очереди — позицию надо выбрать). Выбор волонтёров —
user-picker с поиском на сервере; рядом «Создать нового» — мини-форма (фамилия, имя, Telegram
или телефон). Кнопка «Добавить».

## Действия и куда они ведут

- «Добавить» → «Добавлено заявок: N. Пропущено (уже есть активная заявка): M.»; возврат на
  [карточку позиции](event_detail.md) или туда, откуда открыли (по умолчанию —
  [очередь заявок](pending_applications.md)).
- Ошибки: «Выберите мероприятие.», «Выберите хотя бы одного волонтёра.»

## Бизнес-правила

- Только менеджер/техадмин.
- Заявки создаются тем же пайплайном, что веб-подача и импорт (`create_manual_application`);
  у кого уже есть активная заявка на позицию — пропускается.
- Новый волонтёр создаётся отдельным AJAX-запросом до отправки формы; обязательны фамилия, имя и
  хотя бы один контакт.

## UX: известные проблемы и идеи

- На карточке позиции кнопку видит и тимлид (`can_edit_applications`), но вьюха только для
  менеджера — тимлид получит отказ. ⚠ баг?
