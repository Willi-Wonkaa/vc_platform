// СГЕНЕРИРОВАНО из ../volunteer-web.json — не редактировать
window.CJM_DATA = {
 "title": "Волонтёр — сайт",
 "subtitle": "Вход, анкета, заявки, QR, профиль с часами, достижениями и письмами (состояние на 12.11.2026)",
 "role": "volunteer",
 "channel": "web",
 "nodes": [
  {
   "id": "public",
   "title": "Сайт без входа",
   "emo": "ok",
   "kind": "root",
   "code": "/",
   "screen": "Публичный список открытых мероприятий, плашка «авторизуйтесь», статус «Гость». С 12.11 по умолчанию — оформление Minecraft.",
   "menu": [
    "Войти",
    "Регистрация",
    "Мероприятия"
   ],
   "why": "Видно, куда можно пойти, ещё до регистрации.",
   "fix": "На карточке показывать «осталось N мест» и даты смен — повод зарегистрироваться прямо сейчас.",
   "anchor": {
    "url": "dashboard"
   },
   "page": "pages/dashboard.md"
  },
  {
   "id": "login",
   "title": "Страница входа",
   "emo": "ok",
   "kind": "stage",
   "code": "/login/",
   "screen": "Логин и пароль или вход через Telegram (виджет); ссылка «Зарегистрироваться».",
   "menu": [
    "Войти",
    "Войти через Telegram",
    "Регистрация"
   ],
   "anchor": {
    "url": "login"
   },
   "page": "pages/login.md"
  },
  {
   "id": "tg_magic",
   "title": "Вход по ссылке из бота",
   "emo": "wow",
   "kind": "stage",
   "code": "/auth/tg/<token>/",
   "screen": "Одноразовая ссылка из /weblogin (живёт 5 минут) или Mini App из бота — вход без пароля.",
   "why": "Ноль паролей: из бота сразу в личный кабинет.",
   "fix": "Запоминать устройство, чтобы следующий вход был без ссылки."
  },
  {
   "id": "link_expired",
   "title": "Ссылка устарела",
   "emo": "fuck",
   "kind": "warn",
   "screen": "Ссылка из бота открыта позже чем через 5 минут или повторно — вход не срабатывает.",
   "why": "Человек открыл ссылку с компьютера позже — и «не пускает».",
   "fix": "На странице ошибки — кнопка «Получить новую ссылку в боте» (deep-link t.me/…?start=weblogin)."
  },
  {
   "id": "register",
   "title": "Регистрация на сайте",
   "emo": "ok",
   "kind": "stage",
   "code": "/register/",
   "screen": "Фамилия, имя, отчество, Telegram, телефон, дата рождения, логин, пароль (есть генератор) и обязательная галочка «Регистрируясь, вы соглашаетесь с политикой обработки ПД».",
   "menu": [
    "Сгенерировать пароль",
    "Зарегистрироваться"
   ],
   "why": "Форма длинная (8 полей), но всё объяснено; согласие на ПД — одной галочкой, фиксируется в БД.",
   "fix": "Предложить «Быстрее через Telegram» первой кнопкой — без формы.",
   "anchor": {
    "url": "register"
   },
   "page": "pages/register.md"
  },
  {
   "id": "reg_no_consent",
   "title": "Нет галочки ПД",
   "emo": "fuck",
   "kind": "warn",
   "screen": "Без согласия форма не отправляется: «Без согласия на обработку персональных данных регистрация невозможна».",
   "why": "Мелкое трение, но законное и понятное.",
   "fix": "Подсветить галочку до отправки формы, а не после ошибки."
  },
  {
   "id": "reg_match",
   "title": "Найден похожий профиль",
   "emo": "ok",
   "kind": "warn",
   "screen": "После регистрации плашка: «Мы нашли похожий профиль… подтвердите себя через Telegram-бота», чтобы объединить историю.",
   "why": "Историю не потеряли, но объединение — отдельный шаг через бота.",
   "fix": "Объединять профили по подтверждению в боте автоматически, с понятным итогом «Перенесли 12 мероприятий и 48 часов»."
  },
  {
   "id": "complete",
   "title": "Дозаполнить анкету",
   "emo": "fuck",
   "kind": "stage",
   "code": "/profile/complete/",
   "screen": "После входа через Telegram без ФИО — обязательная анкета (ФИО, ник, телефон) перед любыми действиями; затем возврат туда, куда шёл.",
   "why": "Хотел подать заявку — получил форму. Хорошо, что после неё возвращает обратно.",
   "fix": "Подтянуть максимум из Telegram и спрашивать только недостающее, с прогрессом «осталось 1 поле».",
   "anchor": {
    "url": "complete_profile"
   },
   "page": "pages/complete_profile.md"
  },
  {
   "id": "dashboard",
   "title": "Главная",
   "emo": "ok",
   "kind": "stage",
   "code": "/",
   "screen": "«Здравствуйте, Имя», роль, быстрые действия; при первом визите — гусь-гид проводит тур по платформе.",
   "menu": [
    "Мероприятия",
    "Профиль",
    "Мой QR",
    "Настройки"
   ],
   "why": "Тур снимает страх «где что», но главная волонтёра скупая.",
   "fix": "Показать ближайшую одобренную смену с таймером и кнопкой «Мой QR».",
   "anchor": {
    "url": "dashboard"
   },
   "page": "pages/dashboard.md"
  },
  {
   "id": "events",
   "title": "Мероприятия",
   "emo": "ok",
   "kind": "stage",
   "code": "/events/",
   "screen": "Мероприятия (верхний уровень) → позиции/функции → смены с датами и статусом набора.",
   "anchor": {
    "url": "event_list"
   },
   "page": "pages/event_list.md"
  },
  {
   "id": "event_detail",
   "title": "Карточка мероприятия",
   "emo": "ok",
   "kind": "stage",
   "code": "/events/<id>/",
   "screen": "Описание, место, функции и смены, статус набора, своя заявка и её статус, если уже подавал.",
   "menu": [
    "Подать заявку",
    "Изменить заявку",
    "Отменить"
   ],
   "anchor": {
    "url": "event_detail"
   },
   "page": "pages/event_detail.md"
  },
  {
   "id": "apply",
   "title": "Форма заявки",
   "emo": "ok",
   "kind": "stage",
   "code": "/applications/new/",
   "screen": "Модалка: выбор смен (chip-select), данные подтянуты из профиля.",
   "why": "Быстро, если профиль заполнен.",
   "anchor": {
    "url": "application_create"
   },
   "page": "pages/application_create.md"
  },
  {
   "id": "pool_apply",
   "title": "Заявка на мероприятие (пул)",
   "emo": "ok",
   "kind": "stage",
   "code": "/events/groups/<id>/pool/apply/",
   "screen": "Модалка: удобные дни (chip-select) и необязательный комментарий; тимлид сам выберет позицию.",
   "why": "Не нужно разбираться в функциях: отметил дни, и тимлиды подберут позицию.",
   "anchor": {
    "url": "pool_request_create"
   },
   "page": "pages/pool_request_create.md"
  },
  {
   "id": "applied",
   "title": "Заявка подана",
   "emo": "ok",
   "kind": "stage",
   "screen": "Сообщение об успехе, статус «Новая» на карточке мероприятия; ТЛ и менеджеры получают уведомление.",
   "fix": "Сказать, когда ждать ответа и что он придёт в Telegram."
  },
  {
   "id": "closed",
   "title": "Набор закрыт",
   "emo": "fuck",
   "kind": "warn",
   "screen": "На смене статус «набор закрыт» — подать нельзя.",
   "fix": "Кнопка «Хочу в резерв» и подсказка с ближайшими открытыми сменами.",
   "why": "Тупик: подать нельзя, альтернатив не предложено."
  },
  {
   "id": "decision",
   "title": "Решение по смене",
   "emo": "wow",
   "kind": "proact",
   "screen": "Менеджер одобряет каждую смену отдельно; уведомление приходит в Telegram, статус меняется на карточке и в профиле.",
   "why": "Чёткий ответ по каждому дню.",
   "fix": "Показывать решение и на главной сайта: «Смена 15.05 одобрена — вот твой QR»."
  },
  {
   "id": "no_tg",
   "title": "Нет связи с ботом",
   "emo": "fuck",
   "kind": "warn",
   "screen": "Зарегистрировался на сайте и не подключил Telegram — уведомления и напоминания о смене не приходят.",
   "why": "Узнаёт об одобрении, только если сам зайдёт на сайт.",
   "fix": "После регистрации явный шаг «Подключите Telegram, чтобы получать напоминания» с deep-link."
  },
  {
   "id": "verify_tg",
   "title": "Подтвердить Telegram",
   "emo": "ok",
   "kind": "stage",
   "code": "/profile/verify-telegram/",
   "screen": "Кнопка ведёт в бота (t.me/…?start=verify_…), там «Это вы?» — да/нет.",
   "anchor": {
    "url": "verify_telegram_start"
   }
  },
  {
   "id": "qr",
   "title": "Мой QR",
   "emo": "wow",
   "kind": "stage",
   "code": "/profile/qr/",
   "screen": "Модалка с личным QR-кодом для отметки в штабе (то же, что /get_qr в боте).",
   "why": "Одна кнопка — и отметка в штабе за секунды.",
   "fix": "Добавить QR в Wallet и показывать его на главной в день смены.",
   "anchor": {
    "url": "personal_qr"
   },
   "page": "pages/personal_qr.md"
  },
  {
   "id": "checkin",
   "title": "Отметка и часы",
   "emo": "wow",
   "kind": "proact",
   "screen": "Штаб сканирует QR: приход/уход, часы считаются сами, выдача питания и бейджа отмечается.",
   "why": "Никаких бумажных списков, часы точно не потеряются.",
   "fix": "Сразу показывать «+4 ч» на главной после ухода со смены."
  },
  {
   "id": "profile",
   "title": "Профиль",
   "emo": "wow",
   "kind": "stage",
   "code": "/profile/<id>/",
   "screen": "Часы, мероприятия, статус, соцсети; разделы статистики, достижений и благодарственных писем.",
   "menu": [
    "Статистика",
    "Достижения",
    "Письма",
    "Справка ПГАС",
    "Редактировать"
   ],
   "why": "Весь вклад в одном месте.",
   "fix": "Добавить шкалу «до следующего достижения» и ближайшие смены прямо в профиле.",
   "anchor": {
    "url": "profile_detail"
   },
   "page": "pages/profile_detail.md"
  },
  {
   "id": "stats",
   "title": "Статистика",
   "emo": "wow",
   "kind": "leaf",
   "code": "/profile/<id>/stats/",
   "screen": "Графики часов и мероприятий по сезонам.",
   "why": "Видно свой вклад по сезонам.",
   "fix": "Кнопка «Поделиться» карточкой итогов сезона.",
   "anchor": {
    "url": "profile_stats"
   },
   "page": "pages/profile_stats.md"
  },
  {
   "id": "achievements",
   "title": "Достижения",
   "emo": "wow",
   "kind": "leaf",
   "code": "/profile/<id>/achievements/",
   "screen": "Значки за забеги и категории бегового сообщества.",
   "why": "Игровая мотивация возвращаться.",
   "fix": "Показывать заблокированные значки с условиями получения.",
   "anchor": {
    "url": "profile_achievements"
   },
   "page": "pages/profile_achievements.md"
  },
  {
   "id": "letters",
   "title": "Благодарственные письма",
   "emo": "wow",
   "kind": "leaf",
   "code": "/profile/<id>/letters/<event>/",
   "screen": "Письмо по каждому мероприятию — открыть и скачать.",
   "why": "Документ, который можно приложить к портфолио.",
   "fix": "Присылать письмо в бот сразу после закрытия мероприятия."
  },
  {
   "id": "pgas",
   "title": "Справка ПГАС",
   "emo": "ok",
   "kind": "stage",
   "code": "/profile/pgas-certificate/",
   "screen": "Запрос верификации → менеджер подтверждает → скачать справку PDF.",
   "why": "Полезно студентам, но ждать подтверждения менеджера."
  },
  {
   "id": "settings",
   "title": "Настройки оформления",
   "emo": "wow",
   "kind": "leaf",
   "code": "/settings/",
   "screen": "Оформление Minecraft (по умолчанию) или Nexus, тема светлая/тёмная/как на устройстве; выбор хранится в аккаунте.",
   "why": "Свой маленький мир и аватар — сайт ощущается своим.",
   "fix": "Сделать выбор оформления частью онбординг-тура.",
   "anchor": {
    "url": "settings"
   },
   "page": "pages/settings.md"
  },
  {
   "id": "edit_profile",
   "title": "Редактировать профиль",
   "emo": "ok",
   "kind": "leaf",
   "code": "/profile/edit/",
   "screen": "ФИО, контакты, соцсети; многое уже подтянуто из Telegram.",
   "anchor": {
    "url": "profile_edit"
   },
   "page": "pages/profile_edit.md"
  }
 ],
 "edges": [
  {
   "from": "public",
   "to": "login",
   "action": "Войти"
  },
  {
   "from": "public",
   "to": "register",
   "action": "Регистрация"
  },
  {
   "from": "public",
   "to": "tg_magic",
   "action": "ссылка из бота"
  },
  {
   "from": "tg_magic",
   "to": "link_expired",
   "action": "открыл позже 5 мин",
   "kind": "warn"
  },
  {
   "from": "link_expired",
   "to": "login",
   "action": "вход вручную"
  },
  {
   "from": "tg_magic",
   "to": "complete",
   "action": "нет ФИО в профиле"
  },
  {
   "from": "tg_magic",
   "to": "dashboard",
   "action": "вошёл"
  },
  {
   "from": "login",
   "to": "dashboard",
   "action": "логин/пароль"
  },
  {
   "from": "login",
   "to": "complete",
   "action": "Telegram, анкета пустая"
  },
  {
   "from": "register",
   "to": "reg_no_consent",
   "action": "без галочки ПД",
   "kind": "warn"
  },
  {
   "from": "reg_no_consent",
   "to": "register",
   "action": "поставил галочку"
  },
  {
   "from": "register",
   "to": "reg_match",
   "action": "похожий профиль",
   "kind": "warn"
  },
  {
   "from": "reg_match",
   "to": "verify_tg",
   "action": "подтвердить в боте"
  },
  {
   "from": "register",
   "to": "dashboard",
   "action": "Зарегистрироваться"
  },
  {
   "from": "complete",
   "to": "dashboard",
   "action": "заполнил анкету"
  },
  {
   "from": "dashboard",
   "to": "events",
   "action": "Мероприятия"
  },
  {
   "from": "dashboard",
   "to": "profile",
   "action": "Профиль"
  },
  {
   "from": "dashboard",
   "to": "qr",
   "action": "Мой QR"
  },
  {
   "from": "dashboard",
   "to": "settings",
   "action": "Настройки"
  },
  {
   "from": "events",
   "to": "event_detail",
   "action": "открыл мероприятие"
  },
  {
   "from": "event_detail",
   "to": "apply",
   "action": "Подать заявку"
  },
  {
   "from": "event_detail",
   "to": "closed",
   "action": "набор закрыт",
   "kind": "warn"
  },
  {
   "from": "closed",
   "to": "events",
   "action": "ищет другое"
  },
  {
   "from": "apply",
   "to": "applied",
   "action": "выбрал смены"
  },
  {
   "from": "applied",
   "to": "decision",
   "action": "менеджер решил",
   "kind": "proact"
  },
  {
   "from": "applied",
   "to": "no_tg",
   "action": "Telegram не подключён",
   "kind": "warn"
  },
  {
   "from": "no_tg",
   "to": "verify_tg",
   "action": "подключить бота"
  },
  {
   "from": "decision",
   "to": "qr",
   "action": "в день смены"
  },
  {
   "from": "qr",
   "to": "checkin",
   "action": "показал в штабе"
  },
  {
   "from": "checkin",
   "to": "profile",
   "action": "часы начислены",
   "kind": "proact"
  },
  {
   "from": "profile",
   "to": "stats",
   "action": "Статистика"
  },
  {
   "from": "profile",
   "to": "achievements",
   "action": "Достижения"
  },
  {
   "from": "profile",
   "to": "letters",
   "action": "Письма"
  },
  {
   "from": "profile",
   "to": "pgas",
   "action": "Справка ПГАС"
  },
  {
   "from": "profile",
   "to": "edit_profile",
   "action": "Редактировать"
  },
  {
   "from": "profile",
   "to": "events",
   "action": "снова на забег"
  }
 ]
};
