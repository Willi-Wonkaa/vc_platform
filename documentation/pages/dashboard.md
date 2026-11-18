# /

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

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
