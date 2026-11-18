# Главная

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `dashboard` → `/` |
| Вьюха | `blog.views.dashboard.dashboard` (`blog/views/dashboard.py:12`) |
| Шаблоны | `blog/dashboard.html`<br>`blog/partials/_minecraft_welcome.html`<br>`blog/partials/_appearance_icon.html`<br>`blog/public_event_list.html` |
| Доступ | `has_manager_access`, `is_team_leader` |
| Доступ по ролям (измерено) | Гость ✅ · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `count_applications` ([data_controller.applications](../components/py/data_controller.applications.md))<br>`count_events_with_open_recruitment` ([data_controller.applications](../components/py/data_controller.applications.md))<br>`get_open_incidents` ([services.incidents](../components/py/services.incidents.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`is_team_leader` ([services.roles](../components/py/services.roles.md))<br>`role_label` ([services.roles](../components/py/services.roles.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Вход менеджера»<br>[CJM — Тим-лидер](../journeys/team-leader-web.html) — «Назначен тим-лидером»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Сайт без входа»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Главная» |
| Откуда ведут ссылки | [`account_link`](account_link.md), [`register`](register.md), [`role_invitation_accept`](role_invitation_accept.md) |
| Куда ведёт | [`application_create`](application_create.md), [`event_create`](event_create.md), [`event_detail`](event_detail.md), [`event_list`](event_list.md), [`import_preview`](import_preview.md), `incident_resolve`, [`login`](login.md), [`pending_applications`](pending_applications.md), [`profile_detail`](profile_detail.md), [`public_event_detail`](public_event_detail.md), [`register`](register.md), [`report_period`](report_period.md) |
<!-- generated:end -->

## Зачем страница

Стартовая страница. Гостю — лендинг с объяснением, как стать волонтёром, и списком
ближайших мероприятий; вошедшему — личная сводка и быстрые действия по роли.

## Что видит пользователь

- **Гость** (без входа) — не редиректится на вход, а получает шаблон
  [публичного списка](public_event_list.md) в режиме лендинга: заголовок «Помогай на забегах…»,
  три шага («Выбери забег», «Приходи на смену», «Копи вклад»), кнопки «Открыть бота в Telegram»
  (если задан `TG_BOT_USERNAME`), «Войти», «Регистрация» и блок «Ближайшие мероприятия» —
  опубликованные незавершённые позиции.
- **Вошедший** — «Здравствуйте, <ФИО>», плашка роли и плитки: «Часов всего», «Часов за сезон»,
  «Мероприятий всего». В оформлении «minecraft» — приветственный блок и иконки на плитках.
- **Менеджер / техадмин** дополнительно: плитки «Новых заявок» и «Открытых наборов» и карточку
  «Что нужно посмотреть» — открытые инциденты (коллизия Telegram, «мероприятие идёт» и др.)
  со ссылками на профиль/мероприятие и кнопкой «✓». Пусто — «Новостей нет.»
- Карточка «Быстрые действия»: всем — «Мероприятия» и «Подать заявку» (модалка); менеджеру —
  ещё «Новое мероприятие», «Импорт Excel», «Необработанные заявки», «Отчёт за период».

## Действия и куда они ведут

- «Мероприятия» → [список мероприятий](event_list.md).
- «Подать заявку» → модалка [подачи заявки](application_create.md).
- «Новое мероприятие» → модалка [создания позиции](event_create.md).
- «Импорт Excel» → [импорт заявок](import_preview.md).
- «Необработанные заявки» → [очередь заявок](pending_applications.md).
- «Отчёт за период» → [отчёт за период](report_period.md).
- «✓» у инцидента → `incident_resolve`: инцидент помечается решённым, сообщение «Отмечено как
  решённое.», возврат на главную.
- Гость: «Войти» → [вход](login.md), «Регистрация» → [регистрация](register.md), карточка
  мероприятия → [публичная витрина](public_event_detail.md).

## Бизнес-правила

- Плитки часов и мероприятий берут агрегаты пользователя (`total_hours`, `season_hours`,
  `total_event_count`) — пересчитываются сервисом статистики, а не на странице.
- «Новых заявок» — заявки в статусе `new`; «Открытых наборов» — мероприятия с открытым набором.
- Список инцидентов и плитки менеджера — по `has_manager_access` (менеджер и техадмин).
- Гостевой список: опубликованные позиции, кроме `finished` и прошедших; сортировка по первой
  дате смены, позиции без смен — в конце.

## UX: известные проблемы и идеи

- Инциденты вида «Верификация ПГАС» отфильтрованы из карточки (`kind != 'pgas_verification'`),
  хотя внутри цикла для них есть своя плашка — она никогда не показывается. Если в списке только
  такие инциденты, карточка пустая, но и «Новостей нет.» не выводится. ⚠ баг?
- Тимлид видит те же быстрые действия, что и волонтёр, — ссылки на свои смены/сканер на главной нет.
