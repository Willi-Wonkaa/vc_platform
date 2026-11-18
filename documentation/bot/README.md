# Экраны Telegram-бота

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Триггеров: **79**.

| Триггер | Хендлер | Описание | В путях CJM |
|---|---|---|---|
| [`/allapplications`](cmd.allapplications.md) | `cmd_allapplications` | — | 1 |
| [`/appnotify`](cmd.appnotify.md) | `cmd_appnotify` | Тумблер уведомлений о новых заявках (`notify_applications`) — только для ТЛ/менеджера. Волонтёру команда недоступна: ему | 6 |
| [`/broadcast`](cmd.broadcast.md) | `cmd_broadcast_menu` | Активные (опубликованные) мероприятия — кандидаты для рассылки (bot-update.md §2.4.D). | 1 |
| [`/checkin`](cmd.checkin.md) | `cmd_checkin` | — | 1 |
| [`/events`](cmd.events.md) | `cmd_events` | — | 4 |
| [`/get_qr`](cmd.get_qr.md) | `cmd_get_qr` | Фото QR доступно сразу после первого появления telegram_id в БД. | 1 |
| [`/help`](cmd.help.md) | `cmd_help` | — | 2 |
| [`/login`](cmd.login.md) | `cmd_or_cb_tg_login` | «Вход через Telegram» — узнавание гостя по прошлым заявкам (bot-update.md §2.1.B, узел `login`). Сначала пробуем найти к | 3 |
| [`/myapps`](cmd.myapps.md) | `cmd_myapps` | Мои заявки одним сообщением (bot-update.md §2.2.E): по каждой смене — дата, время и статус цветным маркером, ссылка на п | 1 |
| [`/myevents`](cmd.myevents.md) | `cmd_myevents` | — | 3 |
| [`/publish`](cmd.publish.md) | `cmd_publish_menu` | Список сформированных, но не опубликованных мероприятий (bot-update.md §2.4.C). | 1 |
| [`/register`](cmd.register.md) | `cmd_register` | — | 6 |
| [`/rollcall`](cmd.rollcall.md) | `cmd_roll_call` | — | — |
| [`/start`](cmd.start.md) | `cmd_start` | — | 4 |
| [`/stats`](cmd.stats.md) | `cmd_stats` | — | 1 |
| [`/subscribe`](cmd.subscribe.md) | `cmd_subscribe` | — | 1 |
| [`/webaccess`](cmd.webaccess.md) | `cmd_webaccess` | — | — |
| [`/weblogin`](cmd.weblogin.md) | `cmd_weblogin` | Прислать одноразовую ссылку для входа на сайт (действует 5 минут). Работает сразу после /start — не важно, зарегистриров | 1 |
| [`/wish`](cmd.wish.md) | `cmd_wish` | — | — |
| [`btn:CHECKIN_BUTTON`](btn.CHECKIN_BUTTON.md) | `cmd_checkin` | — | — |
| [`btn:HELP_BUTTON`](btn.HELP_BUTTON.md) | `cmd_help` | — | — |
| [`btn:LOGIN_BUTTON`](btn.LOGIN_BUTTON.md) | `cmd_or_cb_tg_login` | «Вход через Telegram» — узнавание гостя по прошлым заявкам (bot-update.md §2.1.B, узел `login`). Сначала пробуем найти к | — |
| [`btn:ROLL_CALL_BUTTON`](btn.ROLL_CALL_BUTTON.md) | `cmd_roll_call` | — | — |
| [`btn:WISHES_BUTTON`](btn.WISHES_BUTTON.md) | `cmd_wish` | — | — |
| `cb:app_approve:` | `cb_approve` | — | 3 |
| `cb:app_cancel:` | `cb_application_cancel_start` | Отмена заявки — сначала проверяем срок (`late_cancel_hours`), затем спрашиваем обязательную причину (tg-bot.md §4.3.3). | — |
| `cb:app_edit:` | `cb_application_edit_start` | Редактирование заявки (bot-update.md §2.2.F) — экран выбора смен с уже отмеченными текущими сменами заявки; снял все сме | — |
| `cb:app_profile:` | `cb_profile` | — | — |
| `cb:app_reject:` | `cb_reject` | — | 1 |
| `cb:app_shift_approve:` | `cb_shift_approve` | Одобрение заявки НА КОНКРЕТНУЮ СМЕНУ (bot-update.md §2.3.C) — остальные смены той же заявки (если их несколько) не затра | 1 |
| `cb:apply:` | `cb_apply` | «Откликнуться на «…»» — гостя отправляет на регистрацию (запомнив меро), авторизованного волонтёра — сразу на экран выбо | 10 |
| `cb:attend_all:` | `cb_attend_all` | — | 1 |
| `cb:attend_some:` | `cb_attend_some` | — | 1 |
| `cb:cancel_shift:` | `cb_cancel_shift_choice` | — | — |
| `cb:comment:` | `cb_comment_start` | — | — |
| `cb:dismiss` | `cb_dismiss` | — | — |
| `cb:event_apps:` | `cb_event_apps` | Показать все заявки на рассмотрении по меро (tg-bot.md §5.2, TL4). | 2 |
| `cb:event_apps_approve_all:` | `cb_approve_all` | Одобрить все заявки на рассмотрении по меро одним действием (tg-bot.md §5.2, TL4). | 1 |
| `cb:event_attendance:` | `cb_event_attendance` | Явка после завершения меро — «Были все» / «Были не все» (bot-update.md §2.3.D). | 1 |
| `cb:event_broadcast:` | `cb_event_broadcast` | — | 1 |
| `cb:event_publish:` | `cb_event_publish` | — | 1 |
| `cb:events` | `cb_events` | — | — |
| `cb:feedback_comment` | `cb_feedback_comment` | Ждём комментарий к ЭТОЙ оценке; ожидание — в БД, ответ ловит fallback_message (common.py), даже если бот перезапустился  | — |
| `cb:feedback_done` | `cb_feedback_done` | — | — |
| `cb:fn:` | `cb_function_card` | — | — |
| `cb:myapp_edit:` | `cb_application_edit_start` | Редактирование заявки (bot-update.md §2.2.F) — экран выбора смен с уже отмеченными текущими сменами заявки; снял все сме | — |
| `cb:myapp_ok` | `cb_myapp_ok` | — | — |
| `cb:myapps_edit` | `cb_myapps_edit` | — | — |
| `cb:myshift:` | `cb_myshift` | — | — |
| `cb:myshift_cancel:` | `cb_myshift_cancel` | — | 1 |
| `cb:myshift_confirm:` | `cb_myshift_confirm` | — | — |
| `cb:pl_cancel:` | `cb_pool_cancel` | — | — |
| `cb:pl_d:` | `cb_pool_day` | — | — |
| `cb:pl_go:` | `cb_pool_go` | — | — |
| `cb:pl_open:` | `cb_pool_open` | — | — |
| `cb:rate:` | `cb_rate` | Оценка 1–10. Кнопки запроса и «Добавить комментарий» не снимаются по таймеру — человек может ответить и на следующий ден | — |
| `cb:rc:m:` | `cb_roll_mark` | — | — |
| `cb:rc:s:` | `cb_roll_shift` | — | — |
| `cb:rc:star:` | `cb_roll_star` | — | — |
| `cb:register` | `cb_register` | — | 1 |
| `cb:site_volunteer_go` | `cb_site_volunteer_go` | «Продолжить» после перехода с сайта: знакомый аккаунт — сразу ссылка входа; гость — узнавание по прошлым заявкам (/login | — |
| `cb:tg_login` | `cmd_or_cb_tg_login` | «Вход через Telegram» — узнавание гостя по прошлым заявкам (bot-update.md §2.1.B, узел `login`). Сначала пробуем найти к | 1 |
| `cb:tgverify_no:` | `cb_tgverify_no` | «Нет, это не я» — гасим токен и разлогиниваем инициатора на сайте. | — |
| `cb:tgverify_yes:` | `cb_tgverify_yes` | «Да, это я» — верифицируем Telegram и (если был web:*) привязываем реальный id. bot-update.md §2.1.A.0: пользователь при | — |
| `cb:webaccess_cancel` | `cb_webaccess_cancel` | — | — |
| `cb:webaccess_login` | `cb_webaccess_change_login` | — | — |
| `cb:wish_undo:` | `cb_wish_undo` | — | — |
| [`text:⚙️ Управление`](text.Управление.md) | `cmd_allapplications` | — | — |
| [`text:🌐 Перейти на сайт`](text.Перейти_на_сайт.md) | `cmd_weblogin` | Прислать одноразовую ссылку для входа на сайт (действует 5 минут). Работает сразу после /start — не важно, зарегистриров | — |
| [`text:👥 Мои мероприятия (ТЛ)`](text.Мои_мероприятия__ТЛ.md) | `cmd_myevents` | — | — |
| [`text:📅 Мероприятия`](text.Мероприятия.md) | `cmd_events` | — | — |
| [`text:📊 Статистика`](text.Статистика.md) | `cmd_stats` | — | — |
| [`text:📝 Зарегистрироваться`](text.Зарегистрироваться.md) | `cmd_register` | — | — |
| [`text:📝 Мои заявки`](text.Мои_заявки.md) | `cmd_myapps` | Мои заявки одним сообщением (bot-update.md §2.2.E): по каждой смене — дата, время и статус цветным маркером, ссылка на п | — |
| [`text:📢 Опубликовать меро`](text.Опубликовать_меро.md) | `cmd_publish_menu` | Список сформированных, но не опубликованных мероприятий (bot-update.md §2.4.C). | — |
| [`text:📨 Сделать рассылку`](text.Сделать_рассылку.md) | `cmd_broadcast_menu` | Активные (опубликованные) мероприятия — кандидаты для рассылки (bot-update.md §2.4.D). | — |
| [`text:🔐 Авторизоваться на сайте`](text.Авторизоваться_на_сайте.md) | `cmd_weblogin` | Прислать одноразовую ссылку для входа на сайт (действует 5 минут). Работает сразу после /start — не важно, зарегистриров | — |
| [`text:🔔 Заявки: уведомления`](text.Заявки__уведомления.md) | `cmd_appnotify` | Тумблер уведомлений о новых заявках (`notify_applications`) — только для ТЛ/менеджера. Волонтёру команда недоступна: ему | — |
| [`text:🔔 Подписка`](text.Подписка.md) | `cmd_subscribe` | — | — |
<!-- generated:end -->

Команды и кнопки меню — по файлу на каждую; инлайн-колбэки описаны в паспорте команды, где появляются их кнопки. Генерирует `manage.py docs sync` (`blog/devdocs/bot.py`).
