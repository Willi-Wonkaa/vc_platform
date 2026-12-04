# Карта функциональности — React

**Ветка:** `feature/react-frontend`. Исходная ревизия `ee52d3f49611af44ac8364b0e4d67049ecaa97fb`. Только эта ветка. Не изменять main/dev/test, не выполнять merge/deploy.

## Источник истины

- [Индекс экранов](../pages/README.md) (96 паспортов), [матрица доступа](../generated/access-matrix.md), [реестр компонентов](../components/README.md).
- [Правила проекта](../../CLAUDE.md), [регламент](../agent-workflow.md), [клиентский JS](../../blog/static/blog/js/README.md).
- Матрица — инвентаризация функциональности, не замена ACL или исходников. GET в матрице доступа не определяет разрешения POST; контекстные права проверяются сервером. Включены модалки и обработчики, которые индекс считает экранами.
- Актуальное покрытие областей и границы задачи: [план миграции](../react-migration.md). Реестр корней: [main.jsx](../../frontend/src/main.jsx). Исторический список ниже не является статусом полного переноса. Остаток работ: [finalization-plan.md](finalization-plan.md).
- `fest_platform` исключён.

## Единые владельцы компонентов

| ID существующего реестра | React-компонент (целевой) | Источник поведения | Использований в шаблонах |
|---|---|---|---:|
| [modal-form](../components/ui/modal-form.md) | ModalForm | modal.js::bindModalForm | 28 |
| [modal](../components/ui/modal.md) | Modal | modal.js::openModal | 27 |
| [sortable-table](../components/ui/sortable-table.md) | DataTable | tables.js | 23 |
| [chip-select](../components/ui/chip-select.md) | ChipSelect | selects.js::initChipSelects | 21 |
| [confirm](../components/ui/confirm.md) | ConfirmDialog | misc.js | 15 |
| [table-search](../components/ui/table-search.md) | TableSearch | tables.js::initTableFilter | 13 |
| [user-picker](../components/ui/user-picker.md) | UserPicker | selects.js::initRemoteSelect | 10 |
| [chip-single](../components/ui/chip-single.md) | ChipSingle | selects.js | 8 |
| [datepicker](../components/ui/datepicker.md) | DatePicker | calendar.js | 7 |
| [timepicker](../components/ui/timepicker.md) | TimePicker | calendar.js | 2 |
| [copy-text](../components/ui/copy-text.md) | CopyButton | misc.js | 2 |
| [date-range](../components/ui/date-range.md) | DateRangePicker | calendar.js | 1 |
| [infinite-scroll](../components/ui/infinite-scroll.md) | TablePagination | tables.js::initInfiniteScroll | 1 |
| [qr-scanner](../components/ui/qr-scanner.md) | QRScanner | qr-scanner.js::initQrScanner | 1 |
| [shift-chips](../components/ui/shift-chips.md) | ShiftListEditor | forms.js::initShiftChips | 1 |

**Запрещено:** голый select multiple; повторная реализация уже существующего поведения в разных страницах; собственный поиск по подстроке вместо normalizeSearchText/searchMatches; клиентская фильтрация людей только по загруженной порции; дублирование ACL, расчётов часов, статусов, форматов дат. Один владелец DOM: React либо старый виджет с адаптером и cleanup.

## Дополнительные общие семейства (предложение)

| Семейство | Единый владелец | Контракт |
|---|---|---|
| Оболочка | AppShell, Navigation, ThemeController, Toast | base.html, appearance-bootstrap.js, appearance.js, ui.js; видимость и URL из Django |
| Таблицы | DataTable + TableSearch + TablePagination | сортировка, скрытие колонок, поиск по всем словам, ё/е, @, роли, текущая страница/все строки; приватный кэш и ETag |
| Формы | FormField, ModalForm, DatePicker, TimePicker, ChipSelect, ChipSingle, UserPicker | серверная форма, ошибки, CSRF, отмена, next |
| События | EventSummary, ShiftList, ShiftListEditor | EventGroup → Event → EventShift; форматтеры сервера |
| Заявки / явка / выдачи | ApplicationForm, ShiftDecisionControls, AttendanceControls, HandoutControls | решения по сменам, отметки питания/значков, существующие services |
| Графики | StatTile, MetricGrid, Chart, ChartLegend | существующие данные отчётов; не пересчитывать агрегаты в JSX |
| Статусы и действия | StatusPill, ActionButton, ConfirmDialog | серверные статусы и доступные операции |
| Документы | DocumentPreview, ExportAction | существующие PDF/DOCX/XLSX URL и ACL |
| QR | QRScanner, QRParticipantDialog | камера/фото, локальный декодер, черновик, атомарное сохранение, cleanup |
| Системные состояния | LoadingState, ErrorState, EmptyState, JobProgress | единые ожидание, ошибка, повтор, завершение |
| Специализированные редакторы | LetterEditor, JourneyGraph, MigrationWizard | сохранять специализированное поведение, общие примитивы |

## Инвентарь маршрутов (все 96)

Ссылки на паспорта содержат назначение, содержание, действия, канонические компоненты, права, шаблоны и связи. Доменные матрицы — отдельные файлы по мере проверки.

### 01-public-auth

| Экран | URL | Домен |
|---|---|---|
| [Вход на сайт](../pages/login.md) | `/login/` | auth |
| [Вход через Telegram Mini App](../pages/webapp_entry.md) | `/webapp/` | auth |
| [Привязка к существующему профилю](../pages/account_link.md) | `/profile/link-account/` | auth |
| [Регистрация на сайте](../pages/register.md) | `/register/` | auth |
| [Главная](../pages/dashboard.md) | `/` | dashboard |

### 02-events

| Экран | URL | Домен |
|---|---|---|
| [/events/groups/<int:group_id>/dashboard/](../pages/event_group_dashboard.md) | `/events/groups/<int:group_id>/dashboard/` | event_dashboard |
| [/events/groups/<int:group_id>/roster/](../pages/event_group_roster.md) | `/events/groups/<int:group_id>/roster/` | event_dashboard |
| [Подключение Google Таблиц](../pages/google_sheets_settings.md) | `/settings/google-sheets/` | event_sheets |
| [Привязка тимлида из таблицы](../pages/sheet_team_leader_bind.md) | `/events/sheet-leaders/<int:assignment_id>/bind/` | event_sheets |
| [Связать таблицу смен](../pages/event_sheet_link.md) | `/events/groups/<int:group_id>/sheet/link/` | event_sheets |
| [Таблица смен мероприятия](../pages/event_sheet.md) | `/events/groups/<int:group_id>/sheet/` | event_sheets |
| [/events/<int:event_id>/shifts/<int:shift_id>/meals/](../pages/shift_meal_slots.md) | `/events/<int:event_id>/shifts/<int:shift_id>/meals/` | events |
| [Актуальные мероприятия (публично)](../pages/public_event_list.md) | `/public/events/` | events |
| [Архив мероприятий](../pages/event_archive.md) | `/settings/events-archive/` | events |
| [Завершение позиции](../pages/event_close.md) | `/events/<int:event_id>/close/` | events |
| [Закрыть всё мероприятие](../pages/event_group_close.md) | `/events/groups/<int:group_id>/close/` | events |
| [Мероприятие: функции и позиции](../pages/event_group_detail.md) | `/events/groups/<int:group_id>/` | events |
| [Мероприятия](../pages/event_list.md) | `/events/` | events |
| [Новая позиция](../pages/event_create.md) | `/events/new/` | events |
| [Новая смена](../pages/event_shift_add.md) | `/events/<int:event_id>/shifts/add/` | events |
| [Новая функция мероприятия](../pages/event_function_create.md) | `/events/groups/<int:group_id>/functions/new/` | events |
| [Новое мероприятие](../pages/event_group_create.md) | `/events/groups/new/` | events |
| [Позиция мероприятия](../pages/event_detail.md) | `/events/<int:event_id>/` | events |
| [Правка мероприятия](../pages/event_group_edit.md) | `/events/groups/<int:group_id>/edit/` | events |
| [Правка позиции](../pages/event_edit.md) | `/events/<int:event_id>/edit/` | events |
| [Правка смены](../pages/event_shift_edit.md) | `/events/<int:event_id>/shifts/<int:shift_id>/edit/` | events |
| [Публичная витрина позиции](../pages/public_event_detail.md) | `/events/s/<uuid:token>/` | events |
| [Чат смены](../pages/shift_chat_link.md) | `/events/<int:event_id>/shifts/<int:shift_id>/chat/` | events |

### 03-applications

| Экран | URL | Домен |
|---|---|---|
| [Заявка на мероприятие (пул)](../pages/pool_request_create.md) | `/events/groups/<int:group_id>/pool/apply/` | application_pool |
| [Пул заявок мероприятия](../pages/event_group_pool.md) | `/events/groups/<int:group_id>/pool/` | application_pool |
| [Импорт заявок из Excel](../pages/import_preview.md) | `/applications/import/` | applications |
| [Необработанные заявки](../pages/pending_applications.md) | `/applications/pending/` | applications |
| [Отмена заявки](../pages/application_cancel.md) | `/applications/<int:application_id>/cancel/` | applications |
| [Подача заявки на мероприятие](../pages/application_create.md) | `/applications/new/` | applications |
| [Правка своей заявки](../pages/application_edit.md) | `/applications/<int:application_id>/edit/` | applications |
| [Принять все заявки позиции](../pages/event_application_process_all.md) | `/events/<int:event_id>/applications/process-all/` | applications |
| [Принять все заявки](../pages/application_process_all.md) | `/applications/process-all/` | applications |
| [Ручное добавление заявок](../pages/application_manual_create.md) | `/applications/manual-create/` | applications |
| [Правка явки](../pages/participation_edit.md) | `/participations/<int:participation_id>/edit/` | participations |
| [Добавить желающих](../pages/volunteer_wish_add.md) | `/wishes/add/` | volunteer_wishes |
| [Забрать желающего в смену](../pages/volunteer_wish_take_shift.md) | `/wishes/<int:wish_id>/take-shift/` | volunteer_wishes |
| [Правка желающего](../pages/volunteer_wish_edit.md) | `/wishes/<int:wish_id>/edit/` | volunteer_wishes |
| [Табличка желающих](../pages/volunteer_wishes.md) | `/wishes/` | volunteer_wishes |
| [Пользователи](../pages/user_list.md) | `/users/` | volunteers |

### 04-profile

| Экран | URL | Домен |
|---|---|---|
| [Справка для ПГАС](../pages/pgas_certificate_issue.md) | `/profile/<int:user_id>/pgas-certificate/issue/` | pgas |
| [Уточнение данных профиля](../pages/profile_actualize.md) | `/profile/actualize/` | profile_actualize |
| [Благодарственное письмо](../pages/letter_view.md) | `/profile/<int:user_id>/letters/<int:event_id>/` | profiles |
| [Добавить внешний опыт](../pages/external_experience_add.md) | `/profile/experience/add/` | profiles |
| [Дозаполнение профиля](../pages/complete_profile.md) | `/profile/complete/` | profiles |
| [Достижения](../pages/profile_achievements.md) | `/profile/<int:user_id>/achievements/` | profiles |
| [Комментарий к волонтёру](../pages/profile_comment_add.md) | `/profile/<int:user_id>/comment/` | profiles |
| [Правка внешнего опыта](../pages/external_experience_edit.md) | `/profile/experience/<int:exp_id>/edit/` | profiles |
| [Правка чужого профиля (техадмин)](../pages/profile_admin_edit.md) | `/profile/<int:user_id>/admin-edit/` | profiles |
| [Профиль](../pages/profile_detail.md) | `/profile/<int:user_id>/` | profiles |
| [Публичный опыт волонтёра](../pages/public_experience.md) | `/profile/exp/<uuid:token>/` | profiles |
| [Редактирование профиля](../pages/profile_edit.md) | `/profile/edit/` | profiles |
| [Статистика по периодам](../pages/profile_stats.md) | `/profile/<int:user_id>/stats/` | profiles |
| [Доступ к сканеру QR](../pages/qr_scanner_grant.md) | `/management/scanner/grant/` | qr_attendance |
| [Мой QR-код](../pages/personal_qr.md) | `/profile/qr/` | qr_attendance |
| [Сканер QR](../pages/qr_scanner.md) | `/management/scanner/` | qr_attendance |
| [Детали приглашения](../pages/role_invitation_detail.md) | `/management/invitations/<int:invitation_id>/` | role_invitations |
| [Приглашения на роль](../pages/role_invitation_list.md) | `/management/invitations/` | role_invitations |
| [Принятие приглашения на роль](../pages/role_invitation_accept.md) | `/join/<str:token>/` | role_invitations |
| [Создать приглашение на роль](../pages/role_invitation_create.md) | `/management/invitations/new/` | role_invitations |

### 05-admin

| Экран | URL | Домен |
|---|---|---|
| [Граф путей](../pages/analytics_journeys.md) | `/analytics/journeys/` | analytics |
| [Техническая аналитика](../pages/analytics_dashboard.md) | `/analytics/` | analytics |
| [Миграция старой базы](../pages/legacy_migration.md) | `/settings/migration/` | legacy_migration |
| [Миграция: база](../pages/legacy_migration_base.md) | `/settings/migration/bases/<int:base_id>/` | legacy_migration |
| [Миграция: мероприятие](../pages/legacy_migration_group.md) | `/settings/migration/events/<int:group_id>/` | legacy_migration |
| [Новый шаблон письма](../pages/letter_template_create.md) | `/letters/templates/new/` | letters |
| [Редактор письма](../pages/letter_template_editor.md) | `/letters/templates/<int:template_id>/editor/` | letters |
| [Карточка организатора](../pages/organizer_detail.md) | `/organizers/<int:organizer_id>/` | organizations |
| [Карточка организации](../pages/organization_detail.md) | `/organizations/<int:org_id>/` | organizations |
| [Новая локация](../pages/location_create.md) | `/locations/new/` | organizations |
| [Новая организация](../pages/organization_create.md) | `/organizations/new/` | organizations |
| [Новый организатор](../pages/organizer_create.md) | `/organizers/new/` | organizations |
| [Правка локации](../pages/location_edit.md) | `/locations/<int:location_id>/edit/` | organizations |
| [Правка организатора](../pages/organizer_edit.md) | `/organizers/<int:organizer_id>/edit/` | organizations |
| [Правка организации](../pages/organization_edit.md) | `/organizations/<int:org_id>/edit/` | organizations |
| [Отчёты](../pages/report_period.md) | `/reports/period/` | reports |
| [Настройки](../pages/settings.md) | `/settings/` | settings_hub |
| [Новая плюшка](../pages/perk_create.md) | `/perks/new/` | settings_hub |
| [Новая позиция пула](../pages/position_template_create.md) | `/categories/positions/new/` | settings_hub |
| [Новая функция или категория](../pages/category_create.md) | `/categories/new/` | settings_hub |
| [Новое требование](../pages/requirement_create.md) | `/requirements/new/` | settings_hub |
| [Объединение аккаунтов](../pages/account_merge_admin.md) | `/settings/account-merge/` | settings_hub |
| [Правка константы](../pages/const_edit.md) | `/settings/const/<int:const_id>/edit/` | settings_hub |
| [Правка плюшки](../pages/perk_edit.md) | `/perks/<int:perk_id>/edit/` | settings_hub |
| [Правка позиции пула](../pages/position_template_edit.md) | `/categories/positions/<int:template_id>/edit/` | settings_hub |
| [Правка требования](../pages/requirement_edit.md) | `/requirements/<int:requirement_id>/edit/` | settings_hub |
| [Правка функции или категории](../pages/category_edit.md) | `/categories/<int:category_id>/edit/` | settings_hub |
| [Сохранение оформления](../pages/appearance_update.md) | `/settings/appearance/` | settings_hub |
| [Удалённые аккаунты](../pages/account_archive.md) | `/settings/deleted-accounts/` | settings_hub |
| [/tech/notifications/](../pages/tech_notifications.md) | `/tech/notifications/` | tech_special |
| [/tech/ports/](../pages/tech_ports.md) | `/tech/ports/` | tech_special |
| [/tech/special/](../pages/tech_special.md) | `/tech/special/` | tech_special |

## Будущие страницы (не входят в 96)

| Экран | Функции | Общие компоненты |
|---|---|---|
| Лонгрид | главы, фото, текст, ссылки, CTA | Navigation, ActionButton, Section, EventCard |
| Календарь | каталог, дата, статус набора, карточка | EventCard, EventSummary, StatusPill, CalendarView |
| Спецоформление мероприятия | универсальный контент + маршрут при наличии данных | EventSummary, ShiftList, ActionButton |

## Реализованные общие компоненты

- DataTable / TableSearch — полные локальные выборки; первый потребитель event_list.
- VCTableOrder — единые сортировка и группы скрытых столбцов для Django и React.
- RecruitmentMeter — отображает серверные агрегаты набора без пересчёта.
- QRCodeView — личный QR через защищённый PNG, без секретного токена в JSON.
- Form / FormField / FormErrors / SubmitButton — вход и регистрация; DjangoWidget временно переиспользует существующие виджеты.
- password-generator.js — единый внешний генератор для обоих представлений регистрации.
- PageHeader / CardHeading / EmptyState / PostAction — общий каркас, состояния и POST-действия; PeriodStatCard — статистика по периодам.
- DataTable поддерживает обычные таблицы без сортировки и скрытия.
- ServerTable / useServerTable — серверные таблицы. Формы, специализированные редакторы и модалки имеют React-корни, но часть поведения ещё делегируется прежним контроллерам.
- ChipSelect — React-состояние статического локального выбора на дашборде дня и фильтре пула, общий modal-picker для >40 вариантов. DayBars и AchievementPopup — React-представление и обработчики. Остальные потребители старых контроллеров сохраняются до паритета.

## Критерии переноса

Тесты паритета сначала; impact-анализ; один общий компонент, параметры вместо копий. Сессии, CSRF, формы, URL и серверные операции сохраняются. После переноса: сборка, collectstatic, Django check, тесты всех затронутых ролей и сценариев, docs sync, браузерная проверка мобильной версии и обеих тем. Старый DOM/JS удалять только после проверки. Сейчас локальные команды недоступны; не считать тесты пройденными. Журнал work-history не изменён: append-only контракт не поддерживается доступным API без чтения файла.

### Дашборд дня и общий список

REQ-EVT-006/007: `react_event_day.py` передаёт серверные агрегаты и только разрешённые поля. `DataTable` поддерживает динамические столбцы, начальную сортировку, CSS-классы, легенду поиска. `ShiftCell` показывает явку и питание. `DayPicker`, `ChipSelect`, `DayBars`, `PieCharts` — адаптеры текущих канонических контроллеров и серверного SVG; не самостоятельные реализации. Контактные данные скрытой колонки отсутствуют также в JSON и поиске. Полный браузерный паритет ещё не подтверждён.

### Серверная таблица пользователей

Тот же manager_required маршрут, тот же user_table_context. Заголовок X-VC-Table-Format: json выбирает представление; Vary и ETag разделяют HTML/JSON. Сервер ищет до пагинации, клиент не повторяет поиск по части базы. React использует общий DataTable, VCTableOrder (включая фильтры чисел, множеств, исключений), AbortController, private HTTP-cache и сохраняет только предпочтение полной загрузки. Фильтры доступны после полной загрузки, открываются в панели вместо прежнего меню заголовка. Проверить браузерный паритет и размеры. Старый fallback не удалён. CI проверяет контракт и ACL.
