# Регистрация на сайте

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `register` → `/register/` |
| Вьюха | `blog.views.auth.register_view` (`blog/views/auth.py:65`) |
| Шаблоны | `blog/register.html`<br>`blog/account_link.html` |
| Доступ | `is_username_banned` |
| Доступ по ролям (измерено) | Гость ✅ · Волонтёр без профиля ↪ · Волонтёр ↪ · Тимлид (чужое меро) ↪ · Тимлид (своё меро) ↪ · Менеджер ↪ · Техадмин ↪ |
| Компоненты | — |
| Сервисы и данные | `create_user` ([data_controller.users](../components/py/data_controller.users.md))<br>`find_matching_user` ([services.applications](../components/py/services.applications.md))<br>`is_username_banned` ([services.hard_ban](../components/py/services.hard_ban.md))<br>`record_pd_consent` ([services.consents](../components/py/services.consents.md))<br>`registration` ([services.ops_events](../components/py/services.ops_events.md))<br>`remember` ([services.web_credentials](../components/py/services.web_credentials.md))<br>`users_by_telegram_username` ([data_controller.account_merge](../components/py/data_controller.account_merge.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Регистрация на сайте» |
| Откуда ведут ссылки | [`account_link`](account_link.md), [`dashboard`](dashboard.md), [`login`](login.md), [`public_event_list`](public_event_list.md) |
| Куда ведёт | [`dashboard`](dashboard.md), [`login`](login.md), `verify_telegram_start` |
<!-- generated:end -->

## Зачем страница

Самостоятельная регистрация без Telegram-бота: человек создаёт аккаунт с логином и паролем
и сразу может подавать заявки. Аккаунт получает служебный `telegram_id = web_register:<uuid>`
до подтверждения через бота.

## Что видит пользователь

Форма (`blog/forms/auth.py::RegisterForm`): фамилия, имя, отчество (необязательно),
Telegram, номер телефона, дата рождения, логин, пароль и повтор пароля. Обязательная галочка
согласия на обработку персональных данных со ссылкой на политику.

## Действия и куда они ведут

- Успешная регистрация → вход выполняется сразу → `next` или [кабинет](dashboard.md)
  с сообщением «Регистрация завершена. Добро пожаловать!».
- Похоже, что человек уже есть в базе (совпадение по ФИО, Telegram или телефону) →
  аккаунт всё равно создаётся, затем [account_link](account_link.md): просьба подтвердить личность
  через бота, чтобы объединить историю.
- Такой Telegram-username уже есть в базе → второй аккаунт **не создаётся**: страница
  `account_link` ведёт в бота, а введённые логин и пароль запоминаются
  (`services/web_credentials.py`) и применятся к профилю, когда человек нажмёт «Старт» в боте.

## Бизнес-правила

- Telegram-username уникален: один человек — один аккаунт (решение 2026-11-13).
- Согласие на обработку ПД фиксируется (`record_pd_consent(user, 'web_register')`).
- Регистрация пишет событие в ops-бот (`ops_events.registration`).
- Совпадение по ФИО или телефону не блокирует регистрацию: объединение — отдельный шаг
  (`services/account_merge.py`).

## UX: известные проблемы и идеи

- Человеку с уже известным username регистрация «обрывается» переходом в бота. Важно, чтобы
  на `account_link` было ясно, что логин и пароль не потерялись.
