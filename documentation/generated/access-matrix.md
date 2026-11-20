# Матрица доступа «экран × роль»

<!-- СГЕНЕРИРОВАНО blog/tests/test_access_matrix.py — не редактировать. Обновить: DOCS_UPDATE=1 python manage.py test blog.tests.test_access_matrix -->

Измерено тест-клиентом: каждый экран открыт от лица пользователя каждой роли.
✅ открывается · 🔒 просит войти · ↪ перенаправляет (например, на заполнение профиля) · ⛔ запрещено (403/404) · 💥 ошибка сервера · · не проверено (нужен объект, которого нет в фикстуре).

Объекты в адресах (заявка, профиль, участие) принадлежат **другому** волонтёру, поэтому «Волонтёр» здесь — посторонний, а не владелец. Тимлид «своего меро» назначен на мероприятие из адреса.

Роль «волонтёр штаба» в коде пока не существует — колонка появится вместе с ней.

| Экран | Гость | Волонтёр без профиля | Волонтёр | Тимлид (чужое меро) | Тимлид (своё меро) | Менеджер | Техадмин |
|---|---|---|---|---|---|---|---|
| [`account_archive`](../pages/account_archive.md) `/settings/deleted-accounts/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`account_link`](../pages/account_link.md) `/profile/link-account/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`account_merge_admin`](../pages/account_merge_admin.md) `/settings/account-merge/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`analytics_dashboard`](../pages/analytics_dashboard.md) `/analytics/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`analytics_journeys`](../pages/analytics_journeys.md) `/analytics/journeys/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`appearance_update`](../pages/appearance_update.md) `/settings/appearance/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ |
| [`application_cancel`](../pages/application_cancel.md) `/applications/<int:application_id>/cancel/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ |
| [`application_create`](../pages/application_create.md) `/applications/new/` | 🔒 | ↪ | ↪ | ↪ | ↪ | ↪ | ↪ |
| [`application_edit`](../pages/application_edit.md) `/applications/<int:application_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ |
| [`application_manual_create`](../pages/application_manual_create.md) `/applications/manual-create/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`application_process_all`](../pages/application_process_all.md) `/applications/process-all/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ |
| [`category_create`](../pages/category_create.md) `/categories/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`category_edit`](../pages/category_edit.md) `/categories/<int:category_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`complete_profile`](../pages/complete_profile.md) `/profile/complete/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`const_edit`](../pages/const_edit.md) `/settings/const/<int:const_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`dashboard`](../pages/dashboard.md) `/` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`event_application_process_all`](../pages/event_application_process_all.md) `/events/<int:event_id>/applications/process-all/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ |
| [`event_archive`](../pages/event_archive.md) `/settings/events-archive/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_close`](../pages/event_close.md) `/events/<int:event_id>/close/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_create`](../pages/event_create.md) `/events/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_detail`](../pages/event_detail.md) `/events/<int:event_id>/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`event_edit`](../pages/event_edit.md) `/events/<int:event_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_function_create`](../pages/event_function_create.md) `/events/groups/<int:group_id>/functions/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_group_close`](../pages/event_group_close.md) `/events/groups/<int:group_id>/close/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_group_create`](../pages/event_group_create.md) `/events/groups/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_group_dashboard`](../pages/event_group_dashboard.md) `/events/groups/<int:group_id>/dashboard/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`event_group_detail`](../pages/event_group_detail.md) `/events/groups/<int:group_id>/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`event_group_edit`](../pages/event_group_edit.md) `/events/groups/<int:group_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_group_pool`](../pages/event_group_pool.md) `/events/groups/<int:group_id>/pool/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`event_group_roster`](../pages/event_group_roster.md) `/events/groups/<int:group_id>/roster/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`event_list`](../pages/event_list.md) `/events/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`event_sheet`](../pages/event_sheet.md) `/events/groups/<int:group_id>/sheet/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_sheet_link`](../pages/event_sheet_link.md) `/events/groups/<int:group_id>/sheet/link/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_shift_add`](../pages/event_shift_add.md) `/events/<int:event_id>/shifts/add/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`event_shift_edit`](../pages/event_shift_edit.md) `/events/<int:event_id>/shifts/<int:shift_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`external_experience_add`](../pages/external_experience_add.md) `/profile/experience/add/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`external_experience_edit`](../pages/external_experience_edit.md) `/profile/experience/<int:exp_id>/edit/` | · | · | · | · | · | · | · |
| [`google_sheets_settings`](../pages/google_sheets_settings.md) `/settings/google-sheets/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`import_preview`](../pages/import_preview.md) `/applications/import/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`legacy_migration`](../pages/legacy_migration.md) `/settings/migration/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`legacy_migration_base`](../pages/legacy_migration_base.md) `/settings/migration/bases/<int:base_id>/` | · | · | · | · | · | · | · |
| [`legacy_migration_group`](../pages/legacy_migration_group.md) `/settings/migration/events/<int:group_id>/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`letter_template_create`](../pages/letter_template_create.md) `/letters/templates/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`letter_template_editor`](../pages/letter_template_editor.md) `/letters/templates/<int:template_id>/editor/` | · | · | · | · | · | · | · |
| [`letter_view`](../pages/letter_view.md) `/profile/<int:user_id>/letters/<int:event_id>/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ |
| [`location_create`](../pages/location_create.md) `/locations/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`location_edit`](../pages/location_edit.md) `/locations/<int:location_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`login`](../pages/login.md) `/login/` | ✅ | ↪ | ↪ | ↪ | ↪ | ↪ | ↪ |
| [`organization_create`](../pages/organization_create.md) `/organizations/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`organization_detail`](../pages/organization_detail.md) `/organizations/<int:org_id>/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`organization_edit`](../pages/organization_edit.md) `/organizations/<int:org_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`organizer_create`](../pages/organizer_create.md) `/organizers/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`organizer_detail`](../pages/organizer_detail.md) `/organizers/<int:organizer_id>/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`organizer_edit`](../pages/organizer_edit.md) `/organizers/<int:organizer_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`participation_edit`](../pages/participation_edit.md) `/participations/<int:participation_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`pending_applications`](../pages/pending_applications.md) `/applications/pending/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`perk_create`](../pages/perk_create.md) `/perks/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`perk_edit`](../pages/perk_edit.md) `/perks/<int:perk_id>/edit/` | · | · | · | · | · | · | · |
| [`personal_qr`](../pages/personal_qr.md) `/profile/qr/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`pgas_certificate_issue`](../pages/pgas_certificate_issue.md) `/profile/<int:user_id>/pgas-certificate/issue/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`pool_request_create`](../pages/pool_request_create.md) `/events/groups/<int:group_id>/pool/apply/` | 🔒 | ↪ | ↪ | ↪ | ↪ | ↪ | ↪ |
| [`position_template_create`](../pages/position_template_create.md) `/categories/positions/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`position_template_edit`](../pages/position_template_edit.md) `/categories/positions/<int:template_id>/edit/` | · | · | · | · | · | · | · |
| [`profile_achievements`](../pages/profile_achievements.md) `/profile/<int:user_id>/achievements/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`profile_actualize`](../pages/profile_actualize.md) `/profile/actualize/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`profile_admin_edit`](../pages/profile_admin_edit.md) `/profile/<int:user_id>/admin-edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`profile_comment_add`](../pages/profile_comment_add.md) `/profile/<int:user_id>/comment/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`profile_detail`](../pages/profile_detail.md) `/profile/<int:user_id>/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`profile_edit`](../pages/profile_edit.md) `/profile/edit/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`profile_stats`](../pages/profile_stats.md) `/profile/<int:user_id>/stats/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`public_event_detail`](../pages/public_event_detail.md) `/events/s/<uuid:token>/` | · | · | · | · | · | · | · |
| [`public_event_list`](../pages/public_event_list.md) `/public/events/` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`public_experience`](../pages/public_experience.md) `/profile/exp/<uuid:token>/` | · | · | · | · | · | · | · |
| [`qr_scanner`](../pages/qr_scanner.md) `/management/scanner/` | 🔒 | ⛔ | ⛔ | ✅ | ✅ | ✅ | ✅ |
| [`qr_scanner_grant`](../pages/qr_scanner_grant.md) `/management/scanner/grant/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`register`](../pages/register.md) `/register/` | ✅ | ↪ | ↪ | ↪ | ↪ | ↪ | ↪ |
| [`report_period`](../pages/report_period.md) `/reports/period/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`requirement_create`](../pages/requirement_create.md) `/requirements/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`requirement_edit`](../pages/requirement_edit.md) `/requirements/<int:requirement_id>/edit/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`role_invitation_accept`](../pages/role_invitation_accept.md) `/join/<str:token>/` | · | · | · | · | · | · | · |
| [`role_invitation_create`](../pages/role_invitation_create.md) `/management/invitations/new/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`role_invitation_detail`](../pages/role_invitation_detail.md) `/management/invitations/<int:invitation_id>/` | · | · | · | · | · | · | · |
| [`role_invitation_list`](../pages/role_invitation_list.md) `/management/invitations/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`settings`](../pages/settings.md) `/settings/` | 🔒 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| [`sheet_team_leader_bind`](../pages/sheet_team_leader_bind.md) `/events/sheet-leaders/<int:assignment_id>/bind/` | · | · | · | · | · | · | · |
| [`shift_chat_link`](../pages/shift_chat_link.md) `/events/<int:event_id>/shifts/<int:shift_id>/chat/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`shift_meal_slots`](../pages/shift_meal_slots.md) `/events/<int:event_id>/shifts/<int:shift_id>/meals/` | 🔒 | ⛔ | ⛔ | ⛔ | ✅ | ✅ | ✅ |
| [`tech_notifications`](../pages/tech_notifications.md) `/tech/notifications/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`tech_ports`](../pages/tech_ports.md) `/tech/ports/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`tech_special`](../pages/tech_special.md) `/tech/special/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ✅ |
| [`user_list`](../pages/user_list.md) `/users/` | 🔒 | ⛔ | ⛔ | ⛔ | ⛔ | ✅ | ✅ |
| [`volunteer_wish_add`](../pages/volunteer_wish_add.md) `/wishes/add/` | 🔒 | ⛔ | ⛔ | ✅ | ✅ | ✅ | ✅ |
| [`volunteer_wish_edit`](../pages/volunteer_wish_edit.md) `/wishes/<int:wish_id>/edit/` | · | · | · | · | · | · | · |
| [`volunteer_wish_take_shift`](../pages/volunteer_wish_take_shift.md) `/wishes/<int:wish_id>/take-shift/` | · | · | · | · | · | · | · |
| [`volunteer_wishes`](../pages/volunteer_wishes.md) `/wishes/` | 🔒 | ⛔ | ⛔ | ✅ | ✅ | ✅ | ✅ |
| [`webapp_entry`](../pages/webapp_entry.md) `/webapp/` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
