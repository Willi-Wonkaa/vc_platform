# Экраны платформы

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Экранов: **96**, с описанием: **96**, вне путей CJM: **68**.

| Раздел | Страница | Маршрут | В путях CJM | Описание |
|---|---|---|---|---|
| analytics | [Граф путей](analytics_journeys.md) | `/analytics/journeys/` | ⚠ 0 | ✅ |
| analytics | [Техническая аналитика](analytics_dashboard.md) | `/analytics/` | ⚠ 0 | ✅ |
| application_pool | [Заявка на мероприятие (пул)](pool_request_create.md) | `/events/groups/<int:group_id>/pool/apply/` | 1 | ✅ |
| application_pool | [Пул заявок мероприятия](event_group_pool.md) | `/events/groups/<int:group_id>/pool/` | 1 | ✅ |
| applications | [Импорт заявок из Excel](import_preview.md) | `/applications/import/` | 2 | ✅ |
| applications | [Необработанные заявки](pending_applications.md) | `/applications/pending/` | 2 | ✅ |
| applications | [Отмена заявки](application_cancel.md) | `/applications/<int:application_id>/cancel/` | ⚠ 0 | ✅ |
| applications | [Подача заявки на мероприятие](application_create.md) | `/applications/new/` | 2 | ✅ |
| applications | [Правка своей заявки](application_edit.md) | `/applications/<int:application_id>/edit/` | ⚠ 0 | ✅ |
| applications | [Принять все заявки позиции](event_application_process_all.md) | `/events/<int:event_id>/applications/process-all/` | ⚠ 0 | ✅ |
| applications | [Принять все заявки](application_process_all.md) | `/applications/process-all/` | 1 | ✅ |
| applications | [Ручное добавление заявок](application_manual_create.md) | `/applications/manual-create/` | ⚠ 0 | ✅ |
| auth | [Вход на сайт](login.md) | `/login/` | 1 | ✅ |
| auth | [Вход через Telegram Mini App](webapp_entry.md) | `/webapp/` | ⚠ 0 | ✅ |
| auth | [Привязка к существующему профилю](account_link.md) | `/profile/link-account/` | ⚠ 0 | ✅ |
| auth | [Регистрация на сайте](register.md) | `/register/` | 1 | ✅ |
| dashboard | [Главная](dashboard.md) | `/` | 4 | ✅ |
| event_dashboard | [/events/groups/<int:group_id>/dashboard/](event_group_dashboard.md) | `/events/groups/<int:group_id>/dashboard/` | ⚠ 0 | ✅ |
| event_dashboard | [/events/groups/<int:group_id>/roster/](event_group_roster.md) | `/events/groups/<int:group_id>/roster/` | ⚠ 0 | ✅ |
| event_sheets | [Подключение Google Таблиц](google_sheets_settings.md) | `/settings/google-sheets/` | ⚠ 0 | ✅ |
| event_sheets | [Привязка тимлида из таблицы](sheet_team_leader_bind.md) | `/events/sheet-leaders/<int:assignment_id>/bind/` | ⚠ 0 | ✅ |
| event_sheets | [Связать таблицу смен](event_sheet_link.md) | `/events/groups/<int:group_id>/sheet/link/` | ⚠ 0 | ✅ |
| event_sheets | [Таблица смен мероприятия](event_sheet.md) | `/events/groups/<int:group_id>/sheet/` | ⚠ 0 | ✅ |
| events | [/events/<int:event_id>/shifts/<int:shift_id>/meals/](shift_meal_slots.md) | `/events/<int:event_id>/shifts/<int:shift_id>/meals/` | ⚠ 0 | ✅ |
| events | [Актуальные мероприятия (публично)](public_event_list.md) | `/public/events/` | ⚠ 0 | ✅ |
| events | [Архив мероприятий](event_archive.md) | `/settings/events-archive/` | ⚠ 0 | ✅ |
| events | [Завершение позиции](event_close.md) | `/events/<int:event_id>/close/` | 4 | ✅ |
| events | [Закрыть всё мероприятие](event_group_close.md) | `/events/groups/<int:group_id>/close/` | 1 | ✅ |
| events | [Мероприятие: функции и позиции](event_group_detail.md) | `/events/groups/<int:group_id>/` | ⚠ 0 | ✅ |
| events | [Мероприятия](event_list.md) | `/events/` | 3 | ✅ |
| events | [Новая позиция](event_create.md) | `/events/new/` | 2 | ✅ |
| events | [Новая смена](event_shift_add.md) | `/events/<int:event_id>/shifts/add/` | 1 | ✅ |
| events | [Новая функция мероприятия](event_function_create.md) | `/events/groups/<int:group_id>/functions/new/` | ⚠ 0 | ✅ |
| events | [Новое мероприятие](event_group_create.md) | `/events/groups/new/` | ⚠ 0 | ✅ |
| events | [Позиция мероприятия](event_detail.md) | `/events/<int:event_id>/` | 2 | ✅ |
| events | [Правка мероприятия](event_group_edit.md) | `/events/groups/<int:group_id>/edit/` | ⚠ 0 | ✅ |
| events | [Правка позиции](event_edit.md) | `/events/<int:event_id>/edit/` | 1 | ✅ |
| events | [Правка смены](event_shift_edit.md) | `/events/<int:event_id>/shifts/<int:shift_id>/edit/` | ⚠ 0 | ✅ |
| events | [Публичная витрина позиции](public_event_detail.md) | `/events/s/<uuid:token>/` | ⚠ 0 | ✅ |
| events | [Чат смены](shift_chat_link.md) | `/events/<int:event_id>/shifts/<int:shift_id>/chat/` | ⚠ 0 | ✅ |
| legacy_migration | [Миграция старой базы](legacy_migration.md) | `/settings/migration/` | ⚠ 0 | ✅ |
| legacy_migration | [Миграция: база](legacy_migration_base.md) | `/settings/migration/bases/<int:base_id>/` | ⚠ 0 | ✅ |
| legacy_migration | [Миграция: мероприятие](legacy_migration_group.md) | `/settings/migration/events/<int:group_id>/` | ⚠ 0 | ✅ |
| letters | [Новый шаблон письма](letter_template_create.md) | `/letters/templates/new/` | ⚠ 0 | ✅ |
| letters | [Редактор письма](letter_template_editor.md) | `/letters/templates/<int:template_id>/editor/` | ⚠ 0 | ✅ |
| organizations | [Карточка организатора](organizer_detail.md) | `/organizers/<int:organizer_id>/` | ⚠ 0 | ✅ |
| organizations | [Карточка организации](organization_detail.md) | `/organizations/<int:org_id>/` | ⚠ 0 | ✅ |
| organizations | [Новая локация](location_create.md) | `/locations/new/` | ⚠ 0 | ✅ |
| organizations | [Новая организация](organization_create.md) | `/organizations/new/` | ⚠ 0 | ✅ |
| organizations | [Новый организатор](organizer_create.md) | `/organizers/new/` | ⚠ 0 | ✅ |
| organizations | [Правка локации](location_edit.md) | `/locations/<int:location_id>/edit/` | ⚠ 0 | ✅ |
| organizations | [Правка организатора](organizer_edit.md) | `/organizers/<int:organizer_id>/edit/` | ⚠ 0 | ✅ |
| organizations | [Правка организации](organization_edit.md) | `/organizations/<int:org_id>/edit/` | ⚠ 0 | ✅ |
| participations | [Правка явки](participation_edit.md) | `/participations/<int:participation_id>/edit/` | ⚠ 0 | ✅ |
| pgas | [Справка для ПГАС](pgas_certificate_issue.md) | `/profile/<int:user_id>/pgas-certificate/issue/` | ⚠ 0 | ✅ |
| profile_actualize | [Уточнение данных профиля](profile_actualize.md) | `/profile/actualize/` | ⚠ 0 | ✅ |
| profiles | [Благодарственное письмо](letter_view.md) | `/profile/<int:user_id>/letters/<int:event_id>/` | 1 | ✅ |
| profiles | [Добавить внешний опыт](external_experience_add.md) | `/profile/experience/add/` | ⚠ 0 | ✅ |
| profiles | [Дозаполнение профиля](complete_profile.md) | `/profile/complete/` | 1 | ✅ |
| profiles | [Достижения](profile_achievements.md) | `/profile/<int:user_id>/achievements/` | 1 | ✅ |
| profiles | [Комментарий к волонтёру](profile_comment_add.md) | `/profile/<int:user_id>/comment/` | 1 | ✅ |
| profiles | [Правка внешнего опыта](external_experience_edit.md) | `/profile/experience/<int:exp_id>/edit/` | ⚠ 0 | ✅ |
| profiles | [Правка чужого профиля (техадмин)](profile_admin_edit.md) | `/profile/<int:user_id>/admin-edit/` | ⚠ 0 | ✅ |
| profiles | [Профиль](profile_detail.md) | `/profile/<int:user_id>/` | 2 | ✅ |
| profiles | [Публичный опыт волонтёра](public_experience.md) | `/profile/exp/<uuid:token>/` | ⚠ 0 | ✅ |
| profiles | [Редактирование профиля](profile_edit.md) | `/profile/edit/` | 1 | ✅ |
| profiles | [Статистика по периодам](profile_stats.md) | `/profile/<int:user_id>/stats/` | 1 | ✅ |
| qr_attendance | [Доступ к сканеру QR](qr_scanner_grant.md) | `/management/scanner/grant/` | ⚠ 0 | ✅ |
| qr_attendance | [Мой QR-код](personal_qr.md) | `/profile/qr/` | 1 | ✅ |
| qr_attendance | [Сканер QR](qr_scanner.md) | `/management/scanner/` | 1 | ✅ |
| reports | [Отчёты](report_period.md) | `/reports/period/` | 2 | ✅ |
| role_invitations | [Детали приглашения](role_invitation_detail.md) | `/management/invitations/<int:invitation_id>/` | ⚠ 0 | ✅ |
| role_invitations | [Приглашения на роль](role_invitation_list.md) | `/management/invitations/` | ⚠ 0 | ✅ |
| role_invitations | [Принятие приглашения на роль](role_invitation_accept.md) | `/join/<str:token>/` | ⚠ 0 | ✅ |
| role_invitations | [Создать приглашение на роль](role_invitation_create.md) | `/management/invitations/new/` | ⚠ 0 | ✅ |
| settings_hub | [Настройки](settings.md) | `/settings/` | 3 | ✅ |
| settings_hub | [Новая плюшка](perk_create.md) | `/perks/new/` | ⚠ 0 | ✅ |
| settings_hub | [Новая позиция пула](position_template_create.md) | `/categories/positions/new/` | ⚠ 0 | ✅ |
| settings_hub | [Новая функция или категория](category_create.md) | `/categories/new/` | ⚠ 0 | ✅ |
| settings_hub | [Новое требование](requirement_create.md) | `/requirements/new/` | ⚠ 0 | ✅ |
| settings_hub | [Объединение аккаунтов](account_merge_admin.md) | `/settings/account-merge/` | ⚠ 0 | ✅ |
| settings_hub | [Правка константы](const_edit.md) | `/settings/const/<int:const_id>/edit/` | ⚠ 0 | ✅ |
| settings_hub | [Правка плюшки](perk_edit.md) | `/perks/<int:perk_id>/edit/` | ⚠ 0 | ✅ |
| settings_hub | [Правка позиции пула](position_template_edit.md) | `/categories/positions/<int:template_id>/edit/` | ⚠ 0 | ✅ |
| settings_hub | [Правка требования](requirement_edit.md) | `/requirements/<int:requirement_id>/edit/` | ⚠ 0 | ✅ |
| settings_hub | [Правка функции или категории](category_edit.md) | `/categories/<int:category_id>/edit/` | ⚠ 0 | ✅ |
| settings_hub | [Сохранение оформления](appearance_update.md) | `/settings/appearance/` | ⚠ 0 | ✅ |
| settings_hub | [Удалённые аккаунты](account_archive.md) | `/settings/deleted-accounts/` | ⚠ 0 | ✅ |
| tech_special | [/tech/notifications/](tech_notifications.md) | `/tech/notifications/` | ⚠ 0 | ✅ |
| tech_special | [/tech/ports/](tech_ports.md) | `/tech/ports/` | ⚠ 0 | ✅ |
| tech_special | [/tech/special/](tech_special.md) | `/tech/special/` | ⚠ 0 | ✅ |
| volunteer_wishes | [Добавить желающих](volunteer_wish_add.md) | `/wishes/add/` | ⚠ 0 | ✅ |
| volunteer_wishes | [Забрать желающего в смену](volunteer_wish_take_shift.md) | `/wishes/<int:wish_id>/take-shift/` | ⚠ 0 | ✅ |
| volunteer_wishes | [Правка желающего](volunteer_wish_edit.md) | `/wishes/<int:wish_id>/edit/` | ⚠ 0 | ✅ |
| volunteer_wishes | [Табличка желающих](volunteer_wishes.md) | `/wishes/` | ⚠ 0 | ✅ |
| volunteers | [Пользователи](user_list.md) | `/users/` | 1 | ✅ |
<!-- generated:end -->

По файлу на экран. Паспорт каждого файла генерирует `manage.py docs sync`; разделы ниже паспорта пишутся вручную или агентом.
