# Новая позиция

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_create` → `/events/new/` |
| Вьюха | `blog.views.events.event_create` (`blog/views/events.py:568`) |
| Шаблоны | `blog/event_form.html`<br>`blog/partials/_event_form_body.html`<br>`blog/partials/_role_plan_editor.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [datepicker](../components/ui/datepicker.md), [modal-form](../components/ui/modal-form.md), [shift-chips](../components/ui/shift-chips.md), [timepicker](../components/ui/timepicker.md) |
| Сервисы и данные | `event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Черновик»<br>[CJM — Менеджер](../journeys/manager-web.html) — «Создать меро» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_group_detail`](event_group_detail.md), [`import_preview`](import_preview.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Создать позицию (`Event`) — единицу набора внутри мероприятия и функции.

## Что видит пользователь

Модалку «Новая позиция»: мероприятие, название (с подсказками из пула позиций), функция или
название новой функции, описание (до 250 символов), локация, ссылка на чат, категории
(«Функции»), плюшки, требования к волонтёрам, тим-лидеры, ответственный менеджер, план ролей;
кнопка «Создать». Поля закрытия при создании скрыты.

## Действия и куда они ведут

- «Создать» → «Позиция создана.», переход на [карточку позиции](event_detail.md); если открыто
  из импорта (`from_import=1`) — обратно на [превью импорта](import_preview.md).
- Параметры `title`, `group`, `function` в адресе предзаполняют форму.

## Бизнес-правила

- Только менеджер/техадмин.
- Тимлиды и ответственный менеджер назначаются только через эту форму (единая точка назначения).
- Публикация — отдельной кнопкой «📣 Опубликовать» на карточке позиции.

## UX: известные проблемы и идеи

- Масштаб, организация, контактное лицо, пост в канале и Добро.ру убраны из формы (2026-11-11),
  но карточка позиции всё ещё выводит масштаб и организацию.
