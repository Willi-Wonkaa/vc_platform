# Подача заявки на мероприятие

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_create` → `/applications/new/` |
| Вьюха | `blog.views.applications.application_create` (`blog/views/applications.py:26`) |
| Шаблоны | `blog/application_form.html`<br>`blog/partials/_application_form_body.html` |
| Доступ | `login_required`, `can_apply` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ↪ · Волонтёр ↪ · Тимлид (чужое меро) ↪ · Тимлид (своё меро) ↪ · Менеджер ↪ · Техадмин ↪ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal](../components/ui/modal.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `application_missing_fields` ([services.roles](../components/py/services.roles.md))<br>`applications_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`can_apply` ([services.roles](../components/py/services.roles.md))<br>`check_application_requirements` ([services.requirements](../components/py/services.requirements.md))<br>`get_event_by_id` ([data_controller.events](../components/py/data_controller.events.md))<br>`notify_application_submitted` ([services.notifications](../components/py/services.notifications.md))<br>`recalc_user_achievements` ([services.achievements](../components/py/services.achievements.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Заявки с сайта/бота»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Форма заявки» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`public_event_detail`](public_event_detail.md) |
| Куда ведёт | [`application_cancel`](application_cancel.md) |
<!-- generated:end -->

## Зачем страница

Волонтёр подаёт заявку на позицию мероприятия: выбирает смены, функцию и роль.
Отдельной страницы нет — форма открывается **только в модалке** (кнопка «Подать заявку»
на списке мероприятий и в кабинете). Прямой GET без AJAX уводит на [список мероприятий](event_list.md).

## Что видит пользователь

Модалка с формой: мероприятие (позиция), **смены** ([chip-select](../components/ui/chip-select.md);
подсказка «если не выбрать ни одной смены — заявка подаётся на все открытые смены»),
функции, роль в мероприятии, кнопка «Отправить заявку». При редактировании существующей
заявки — ещё ссылка «Отказаться от участия».

## Действия и куда они ведут

- «Отправить заявку» → заявка создаётся, модалка закрывается.
- Незаполненный профиль → форма не открывается; вместо неё плашка «Заполните … в личном
  кабинете», повторный клик ведёт на [редактирование профиля](profile_edit.md) с возвратом сюда.
- Уже есть активная заявка на эту позицию → открывается [редактирование](application_edit.md) существующей.

## Бизнес-правила

- REQ-APP-002: подать заявку может пользователь с ФИО и хотя бы одним способом
  связи (телефон, ник/id Telegram, email, ВК, Инстаграм); подтверждение Telegram не нужно:
  `roles.can_apply` / `application_missing_fields`. Иначе — плашка «Заполните … хотя бы один способ связи» со ссылкой на профиль.
- Только на **опубликованное** мероприятие (`published_at`); иначе — «ещё не опубликовано».
- Дубли на сайте запрещены: при активной заявке (`new`/`approved`) открывается её редактирование.
  Excel-импорт по-прежнему допускает дубли (db.md, правило 3).
- Решение по заявке принимается **на каждую смену** (`ApplicationShiftDecision`);
  `Application.status` — производный.

## UX: известные проблемы и идеи

- Подсказка «не выбрал смены — подаёшься на все» неочевидна. Возможно, лучше по умолчанию
  отмечать все открытые смены чипами, чтобы выбор был виден.
