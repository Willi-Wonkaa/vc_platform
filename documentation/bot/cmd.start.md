# D:/Git/start — приветствие

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `/start` |
| Хендлер | `cmd_start` (`tg_bot/handlers/common.py:72`) |
| Тексты | `templates_text/common/site_volunteer_intro.txt`<br>`templates_text/common/start_new.txt`<br>`templates_text/common/start_returning.txt`<br>`templates_text/common/verify_invalid.txt`<br>`templates_text/common/verify_prompt.txt`<br>`templates_text/common/web_credentials_invalid.txt`<br>`templates_text/common/web_credentials_login_taken.txt`<br>`templates_text/common/web_credentials_other_user.txt`<br>`templates_text/common/web_credentials_saved.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | [Бот — Гость](../journeys/guest-bot.html) — «Первое касание»<br>[Бот — Менеджер](../journeys/manager-bot.html) — «Меню менеджера»<br>[Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Меню тим-лидера»<br>[Волонтёр — Telegram-бот @runc_vc_bot](../journeys/volunteer-bot.html) — «Первый /start» |
<!-- generated:end -->

## Зачем

Первая точка входа в бота и обработчик deep-link'ов с сайта (вход, подтверждение Telegram, привязка логина).

## Что видит пользователь

- **Новый или гость:** «Привет! Я бот волонтёров бегового сообщества», список команд (/events, /login, /register, /get_qr, /subscribe, /help) и согласие на обработку ПД; меню гостя: 📅 Мероприятия, 📱 QR код, 📝 Зарегистрироваться, 🔑 Войти, 🔔 Подписка, 🔐 Авторизоваться на сайте, ℹ️ Помощь.
- **Вернувшийся:** «С возвращением, имя!», статус, короткий список команд; главное меню по роли: 📱 QR код, ✋ Отметиться на смене, 📅 Мероприятия, 📝 Мои заявки, 📊 Статистика, 🔔 Подписка, 🌐 Перейти на сайт, 🔑 Изменить пароль; тимлиду — 📋 Провести чек-ин, 👥 Мои мероприятия (ТЛ); менеджеру — ⚙️ Управление, 📢 Опубликовать меро, 📨 Сделать рассылку; тимлиду и менеджеру — 🔔 Заявки: уведомления, 🙋 Желающие; всем — ℹ️ Помощь.
- **Deep-link'и:** `weblogin` — ссылка входа на сайт; `volunteer` — интро «Уже наш волонтёр?» с кнопкой «Продолжить»; `weblogin_<токен>` — сохранение логина/пароля с сайта и ссылка входа; `verify_<токен>` — «ФИО сейчас пытается подтвердить телеграм» с кнопками да/нет.

## Бизнес-правила

- Пользователь создаётся по `telegram_id` при первом сообщении; без регистрации он гость.
- При /start фиксируется согласие на обработку ПД (`record_bot_pd_consent`) и обновляется список команд чата по роли.
- Ошибки привязки логина: «другой пользователь», «логин занят», «недействительно» — после них всё равно присылается ссылка входа.

## UX: известные проблемы и идеи

- Ссылка на политику ПД — на Яндекс.Диске, захардкожена в тексте шаблона.
