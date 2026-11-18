# /register/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `register` → `/register/` |
| Вьюха | `blog.views.auth.register_view` (`blog/views/auth.py:60`) |
| Шаблоны | `blog/register.html`<br>`blog/account_link.html` |
| Доступ | без проверок в коде вьюхи |
| Компоненты | — |
| Сервисы и данные | `create_user` ([data_controller.users](../components/py/data_controller.users.md))<br>`find_matching_user` ([services.applications](../components/py/services.applications.md))<br>`record_pd_consent` ([services.consents](../components/py/services.consents.md))<br>`registration` ([services.ops_events](../components/py/services.ops_events.md))<br>`remember` ([services.web_credentials](../components/py/services.web_credentials.md))<br>`users_by_telegram_username` ([data_controller.account_merge](../components/py/data_controller.account_merge.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Регистрация на сайте» |
| Откуда ведут ссылки | [`account_link`](account_link.md), [`dashboard`](dashboard.md), [`login`](login.md), [`public_event_list`](public_event_list.md) |
| Куда ведёт | [`dashboard`](dashboard.md), [`login`](login.md), `verify_telegram_start` |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
