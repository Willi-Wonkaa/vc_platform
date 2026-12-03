# Каталог компонентов

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
## Задача → компонент (UI)

| Задача | Компонент | Использований |
|---|---|---|
| выбрать **несколько** значений из известного списка | [Выбор нескольких значений (чипы)](ui/chip-select.md) | 21 |
| выбрать **одно** значение из короткого списка чипами | [Выбор одного значения чипами](ui/chip-single.md) | 8 |
| выбрать **людей** (поиск по всей базе на сервере) | [Выбор людей из всей базы](ui/user-picker.md) | 10 |
| открыть карточку, форму или подтверждение поверх страницы | [Модальное окно / bottom-sheet](ui/modal.md) | 27 |
| отправить форму без ухода со страницы | [Форма в модалке](ui/modal-form.md) | 28 |
| список/таблица с сортировкой и скрытием колонок | [Сортируемая таблица](ui/sortable-table.md) | 23 |
| поиск по строкам таблицы (все слова, ё/е, без регистра) | [Поиск по таблице](ui/table-search.md) | 13 |
| длинный список с «Показать ещё» / «Подгрузить всё» | [Подгрузка таблицы порциями](ui/infinite-scroll.md) | 1 |
| ввести одну дату | [Выбор даты](ui/datepicker.md) | 7 |
| ввести период «с — по» | [Диапазон дат](ui/date-range.md) | 1 |
| ввести время | [Выбор времени](ui/timepicker.md) | 2 |
| спросить «точно?» перед опасным действием | [Подтверждение действия](ui/confirm.md) | 15 |
| скопировать ссылку/текст по кнопке | [Копирование в буфер](ui/copy-text.md) | 2 |
| сканировать QR камерой или фото | [QR-сканер](ui/qr-scanner.md) | 1 |
| собрать в форме список **новых смен** (дата, время, сколько нужно) | [Ввод списка смен чипами](ui/shift-chips.md) | 1 |

## ⛔ Устаревшее — в новом коде не использовать

| Вариант | Чем заменить | Осталось мест |
|---|---|---|
| [Голый <select multiple>](ui/select-multiple.md) | [Выбор нескольких значений (чипы)](ui/chip-select.md) | 0 |

## Пулы Python (сервисы и контроллер данных)

| Модуль | Назначение |
|---|---|
| [`services.account_archive`](py/services.account_archive.md) | Удаление аккаунта тех. админом — через архив на 30 дней (решение 2026-11-13). |
| [`services.account_merge`](py/services.account_merge.md) | Объединение веб-регистрации со старым профилем при подтверждении Telegram. |
| [`services.achievements`](py/services.achievements.md) | Движок системы достижений (achievements.md, этап «Ядро + auto-достижения»). |
| [`services.analytics`](py/services.analytics.md) | Агрегация событий активности (analytics_*) для дашборда аналитики. |
| [`services.appearance`](py/services.appearance.md) | Личные предпочтения и визуальный контекст; контракт — appearance-system.md. |
| [`services.application_pool`](py/services.application_pool.md) | Пул заявок на мероприятие (REQ-APP-003/004). |
| [`services.applications`](py/services.applications.md) | Обработка заявок: матчинг с профилем, approve/reject, авто-создание participations. |
| [`services.attendance`](py/services.attendance.md) | Статус явки участия — одно правило для таблицы на сайте и переклички в боте. |
| [`services.backup`](py/services.backup.md) | Бэкап базы (2026-11-13): кнопка «💾 Бэкап» в техботе и ежедневный в 23:55 МСК. |
| [`services.birthdays`](py/services.birthdays.md) | Дни рождения в боте (решение пользователя 2026-11-14). |
| [`services.bot_checkin`](py/services.bot_checkin.md) | Отметка на смене через бота: запросы волонтёров и перекличка тим-лидера. |
| [`services.charts`](py/services.charts.md) | Рендер графиков в PNG (matplotlib) для встраивания в PDF-отчёты как <img data:...> |
| [`services.consents`](py/services.consents.md) | Согласие на обработку персональных данных: документ и фиксация согласия |
| [`services.dobro`](py/services.dobro.md) | Добро.ру: отметка «часы выставлены» и рассылка об этом (REQ-NTF-001). |
| [`services.docx_report`](py/services.docx_report.md) | Генерация отчётов в DOCX (python-docx) — заменяет прежний PDF-рендер. |
| [`services.event_archive`](py/services.event_archive.md) | Удаление мероприятия менеджером — через архив на сутки (решение 2026-11-12). |
| [`services.event_closing`](py/services.event_closing.md) | Завершение позиций (REQ-EVT-003): одна позиция — для `event_close`, пачкой — для |
| [`services.event_day_dashboard`](py/services.event_day_dashboard.md) | REQ-EVT-006 «Дашборд дня» и REQ-EVT-007 «Общий список» мероприятия. |
| [`services.event_functions`](py/services.event_functions.md) | Функции мероприятия при ручном создании: мероприятие → функции → позиции. |
| [`services.event_groups`](py/services.event_groups.md) | Сводки мероприятий: независимые агрегаты не перемножают смены, заявки и менеджеров. |
| [`services.event_recruitment`](py/services.event_recruitment.md) | «Открыть набор на всё мероприятие» (решение 2026-11-13): одна кнопка вместо |
| [`services.event_sheets`](py/services.event_sheets.md) | FaP: ACL, атомарный импорт, стабильные ID и явный обмен без скрытого overwrite. |
| [`services.event_timeline`](py/services.event_timeline.md) | Таймлайн «Жизнь мероприятия» (reports_template.md): данные для графика — |
| [`services.experience`](py/services.experience.md) | Блок «Мой опыт» (раздел 3): объединяет системный волонтёрский опыт (участия в |
| [`services.fap_functions`](py/services.fap_functions.md) | ФиП → функции мероприятия (решение пользователя 2026-11-13). |
| [`services.fap_import`](py/services.fap_import.md) | Импорт ФиП в мероприятие по функциям (решение пользователя 2026-11-13). |
| [`services.fap_workbook`](py/services.fap_workbook.md) | Чистое чтение/запись единственного листа FaP «Смены», без доступа к БД. |
| [`services.formatting`](py/services.formatting.md) | Единые форматтеры даты/времени для отчётов, экспортов и справок. |
| [`services.google_sheets`](py/services.google_sheets.md) | Google Sheets REST: только разрешённые Google URL, ключи не попадают в HTML/логи. |
| [`services.handouts`](py/services.handouts.md) | Общие операции выдачи для QR и таблицы позиции; данные только через контроллер. |
| [`services.hard_ban`](py/services.hard_ban.md) | Стоп-лист «не работаем с …» (REQ-ROLE-005). |
| [`services.health_alerts`](py/services.health_alerts.md) | REQ-ADM-006: доставка красных оповещений хелсчека в технический бот. |
| [`services.hq`](py/services.hq.md) | Штаб на день мероприятия (REQ-ROLE-002): назначение менеджером и проверка. |
| [`services.impersonation`](py/services.impersonation.md) | Вход техадмина под пользователем (REQ-ADM-001, REQ-ADM-002). |
| [`services.import_applications`](py/services.import_applications.md) | Импорт заявок из Excel (архитектура.md 4.2, db.md раздел applications). |
| [`services.incidents`](py/services.incidents.md) | Инциденты для раздела «Главное» менеджера — чек-лист того, что требует внимания |
| [`services.journey_graph`](py/services.journey_graph.md) | REQ-STAT-002 / REQ-STAT-003: граф пользовательских путей (теханалитика), версия 2. |
| [`services.legacy_import`](py/services.legacy_import.md) | Идентичность людей старой базы: отпечатки контактов и сопоставление с аккаунтами. |
| [`services.legacy_migration`](py/services.legacy_migration.md) | Поэтапная миграция старых баз (documentation/legacy-migration.md). |
| [`services.legacy_workbook`](py/services.legacy_workbook.md) | Чтение листа «База» без обращений к БД и без исполнения формул Excel. |
| [`services.letter_render`](py/services.letter_render.md) | Рендер благодарственных писем поверх PDF-фона (letter-templates.md). |
| [`services.migration_jobs`](py/services.migration_jobs.md) | Фоновые загрузки миграции: люди базы и колонки — с процентом и отменой. |
| [`services.moderation`](py/services.moderation.md) | Модерация пользователей: блэклист, вывод из ЧС, верификация для справки ПГАС. |
| [`services.notification_queue`](py/services.notification_queue.md) | Очередь оповещений для техадмина (REQ-ADM-004; documentation/specs/admin.md). |
| [`services.notifications`](py/services.notifications.md) | Диспетчер уведомлений в Telegram-бота (Этап 8, architecture.md разд. 4). |
| [`services.ops_bot`](py/services.ops_bot.md) | Логика технического бота (ops_bot, 2026-11-13): доступ, темы, тексты отчётов. |
| [`services.ops_events`](py/services.ops_events.md) | События для технического бота (ops_bot, 2026-11-13). |
| [`services.organization_report`](py/services.organization_report.md) | Отчёт по организации (reports_template.md «Отчёт по организации»): профиль, |
| [`services.person_report`](py/services.person_report.md) | Отчёт по человеку (reports_template.md «Отчёт по человеку»): блоки A-F. |
| [`services.pgas_certificate`](py/services.pgas_certificate.md) | Справка ВЦ о работе волонтёра для ПГАС. Здесь — вся доменная логика справки: |
| [`services.pgas_pdf`](py/services.pgas_pdf.md) | Пайплайн генерации PDF справки ПГАС: .docx (с сохранённым оформлением) → |
| [`services.phones`](py/services.phones.md) | Телефон волонтёра: только российские мобильные (SIM) номера. |
| [`services.port_health`](py/services.port_health.md) | REQ-ADM-003: мониторинг портов прода с тестового стенда. |
| [`services.position_pool`](py/services.position_pool.md) | Пул функций и типовых позиций забегов: базовый набор, подсказки и классификация. |
| [`services.position_stats`](py/services.position_stats.md) | REQ-EVT-005: блок «Ситуация» на странице позиции — набор, явка, питание, значки. |
| [`services.profile_completion`](py/services.profile_completion.md) | Единый состав полной анкеты и её заполненность, без обращений к БД. |
| [`services.profile_conflicts`](py/services.profile_conflicts.md) | Расхождения анкеты с загруженными старыми базами (решение пользователя 2026-11-11). |
| [`services.qr_attendance`](py/services.qr_attendance.md) | Персональный QR и ACL фактического входа/выхода; db.md, раздел QR. |
| [`services.qr_style`](py/services.qr_style.md) | ОТКЛЮЧЕНО 2026-11-18 (не используется): ~8% кодов не читал сканер сайта (jsQR) — |
| [`services.react_user_table`](py/services.react_user_table.md) | Presentation-only JSON contract for the existing manager-protected users list. |
| [`services.report_builders`](py/services.report_builders.md) | Сборка конкретных отчётов в DOCX (reports_template.md) поверх `DocxBuilder`. |
| [`services.report_exports`](py/services.report_exports.md) | Сырые построчные выгрузки и данные для отчётов-документов |
| [`services.reports`](py/services.reports.md) | Отчёт за период и вспомогательная аналитика (ERP-дашборд «Отчёты»). |
| [`services.requirements`](py/services.requirements.md) | Проверка соответствия волонтёра требованиям мероприятия при подаче заявки. |
| [`services.role_invitations`](py/services.role_invitations.md) | Многоразовые приглашения: истекает ссылка, выданные роли остаются. |
| [`services.roles`](py/services.roles.md) | Резолвинг ролей и контекстных прав тим-лидера (access-control.md). |
| [`services.roster_exports`](py/services.roster_exports.md) | Реестр людей и их смен по мероприятию/позиции, включая необработанные заявки. |
| [`services.shift_chats`](py/services.shift_chats.md) | Чат на каждую смену (2026-11-13). |
| [`services.shift_overlaps`](py/services.shift_overlaps.md) | Пересекающиеся по времени смены одного человека в разных функциях (решение 2026-11-13). |
| [`services.shift_reminders`](py/services.shift_reminders.md) | Напоминания волонтёрам о сменах в Telegram (через очередь bot_outbox). |
| [`services.shift_roles`](py/services.shift_roles.md) | Роли людей в смене (решение пользователя 2026-11-11). |
| [`services.social_profiles`](py/services.social_profiles.md) | Чистая нормализация имён соцсетей и восстановление ссылок, без сетевых запросов. |
| [`services.stars`](py/services.stars.md) | «Крутышка» — звезда «рекомендую» от тим-лидера за конкретную смену (решение 2026-11-14). |
| [`services.stats`](py/services.stats.md) | Пересчёт кэш-агрегатов пользователя и churn (db.md, бизнес-правила 1, 9). |
| [`services.stats_cards`](py/services.stats_cards.md) | Периодическая статистика волонтёра — «карточки за период» (achievements.md, |
| [`services.telegram_auth`](py/services.telegram_auth.md) | Проверка Telegram WebApp `initData` (Mini App, db.md правило 8, architecture.md §2.1). |
| [`services.telegram_verify`](py/services.telegram_verify.md) | Подтверждение владения Telegram из личного кабинета («Подтвердить телеграм»). |
| [`services.user_presence`](py/services.user_presence.md) | Был ли человек на сайте и начинал ли диалог с ботом (REQ-UI-002). |
| [`services.user_table`](py/services.user_table.md) | Read model for the user table, including a revision for private browser caching. |
| [`services.volunteer_card`](py/services.volunteer_card.md) | Сводка о волонтёре для принятия решения по заявке (тимлид, менеджер) — REQ-TL-001. |
| [`services.volunteer_wishes`](py/services.volunteer_wishes.md) | Табличка желающих: разбор сообщений, сопоставление с мероприятием, ACL. |
| [`services.volunteers_report`](py/services.volunteers_report.md) | Отчёт по волонтёрам (reports_template.md «Отчёт по волонтёрам»): сводная |
| [`services.web_auth`](py/services.web_auth.md) | Вспомогательные функции браузерного входа через Telegram (раздел 2b). |
| [`services.web_credentials`](py/services.web_credentials.md) | Логин и пароль, введённые при веб-регистрации, когда Telegram уже в базе (2026-11-13). |
| [`data_controller.account_archive`](py/data_controller.account_archive.md) | Доступ к данным: архив удалённых аккаунтов в отдельной БД `archive`. |
| [`data_controller.account_merge`](py/data_controller.account_merge.md) | Доступ к данным: объединение аккаунтов (веб-регистрация → старый профиль). |
| [`data_controller.achievements`](py/data_controller.achievements.md) | Доступ к данным: система достижений (achievements.md). |
| [`data_controller.analytics`](py/data_controller.analytics.md) | Доступ к данным: техническая аналитика (телеметрия техадмин-дашборда). |
| [`data_controller.appearance`](py/data_controller.appearance.md) |  |
| [`data_controller.application_pool`](py/data_controller.application_pool.md) | Пул заявок на мероприятие (REQ-APP-003/004): CRUD заявок в пул и их дней. |
| [`data_controller.applications`](py/data_controller.applications.md) | Доступ к данным: заявки, привязка смен, участия (явка), запросы фидбека. |
| [`data_controller.auth_tokens`](py/data_controller.auth_tokens.md) | Доступ к данным: одноразовые токены Telegram-входа/верификации и веб-сессии. |
| [`data_controller.bot_queue`](py/data_controller.bot_queue.md) | Доступ к данным: инфраструктура очередей бота — исходящие сообщения (`BotOutbox`) |
| [`data_controller.checkin`](py/data_controller.checkin.md) | Тонкий CRUD отметки через бота: запросы волонтёров и переклички тим-лидеров. |
| [`data_controller.event_groups`](py/data_controller.event_groups.md) | Тонкий доступ к мероприятиям верхнего уровня; позиции остаются в events.py. |
| [`data_controller.event_sheets`](py/data_controller.event_sheets.md) | CRUD связи FaP, планов, назначений и зашифрованной Google-интеграции. |
| [`data_controller.events`](py/data_controller.events.md) | Доступ к данным: мероприятия, смены, категории, staff, публикация и рассылка. |
| [`data_controller.hard_ban`](py/data_controller.hard_ban.md) | Доступ к данным: стоп-лист `HardBan` (REQ-ROLE-005). Только CRUD и простые фильтры; |
| [`data_controller.hq`](py/data_controller.hq.md) | Доступ к данным: штаб на день мероприятия (`EventDayStaff`, REQ-ROLE-002). |
| [`data_controller.journey`](py/data_controller.journey.md) | Доступ к данным: граф пользовательских путей (REQ-STAT-002/003). Техническая аналитика — |
| [`data_controller.legacy_import`](py/data_controller.legacy_import.md) | Тонкий CRUD загрузки старой базы; все изменения аудируются. |
| [`data_controller.legacy_migration`](py/data_controller.legacy_migration.md) | Тонкий CRUD поэтапной миграции старых баз, версий ФиП, пула позиций и |
| [`data_controller.letters`](py/data_controller.letters.md) | Доступ к данным: шаблоны благодарственных писем и шрифты для них |
| [`data_controller.ops`](py/data_controller.ops.md) | Доступ к данным технического бота: подписчики, очередь событий, журнал действий. |
| [`data_controller.orgs`](py/data_controller.orgs.md) | Доступ к данным: организации, организаторы, их связи, взаимодействия и локации. |
| [`data_controller.port_health`](py/data_controller.port_health.md) | Доступ к данным: проверки портов прода с тестового стенда (`PortHealthCheck`, REQ-ADM-003). |
| [`data_controller.qr_attendance`](py/data_controller.qr_attendance.md) | Тонкий CRUD личных QR, прав сканирования и фактических отметок. |
| [`data_controller.querysets`](py/data_controller.querysets.md) | Базовые ленивые queryset'ы для аналитики (отчёты) + скалярные срезы. |
| [`data_controller.reference`](py/data_controller.reference.md) | Доступ к данным: справочные и вспомогательные сущности — |
| [`data_controller.reminders`](py/data_controller.reminders.md) | Доступ к данным: напоминания о сменах (`ShiftReminder`) и согласия на обработку |
| [`data_controller.requirements`](py/data_controller.requirements.md) | Доступ к данным: требования мероприятий, их привязка к меро и исключения по юзерам. |
| [`data_controller.role_invitations`](py/data_controller.role_invitations.md) | Записи приглашений и аудит использования; bearer-токены не логируются. |
| [`data_controller.shift_roles`](py/data_controller.shift_roles.md) | Роли в сменах и ссылка Добро.ру мероприятия (2026-11-11). |
| [`data_controller.stars`](py/data_controller.stars.md) | Тонкий CRUD «крутышек» (VolunteerStar) — правила в blog/services/stars.py. |
| [`data_controller.users`](py/data_controller.users.md) | Доступ к данным: пользователи и ролевые записи (менеджер / тим-лидер). |
| [`data_controller.volunteer_wishes`](py/data_controller.volunteer_wishes.md) | Табличка желающих: тонкий CRUD строк `volunteer_wishes`. |
<!-- generated:end -->

Прежде чем писать новый виджет, функцию выборки или сервис — найди готовое здесь.
Таблицы ниже генерирует `manage.py docs sync`; описания — в файлах компонентов.
