# /profile/<int:user_id>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_detail` → `/profile/<int:user_id>/` |
| Вьюха | `blog.views.profiles.profile_detail` (`blog/views/profiles.py:113`) |
| Шаблоны | `blog/profile_self.html`<br>`blog/partials/_appearance_icon.html`<br>`blog/partials/_profile_completion.html`<br>`blog/partials/_experience_block.html`<br>`blog/profile_manage.html`<br>`blog/partials/_volunteer_profile_fields.html` |
| Доступ | `login_required`, `can_manage_wishes`, `can_view_questionnaire`, `has_extended_access_to_profile`, `has_manager_access`, `is_team_leader`, `is_temp_team_leader` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md), [copy-text](../components/ui/copy-text.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `active_application_rows` ([services.applications](../components/py/services.applications.md))<br>`build_experience` ([services.experience](../components/py/services.experience.md))<br>`can_manage_wishes` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`can_view_questionnaire` ([services.profile_completion](../components/py/services.profile_completion.md))<br>`earned_achievements_count` ([services.achievements](../components/py/services.achievements.md))<br>`event_shifts_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`event_staff_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`is_team_leader` ([services.roles](../components/py/services.roles.md))<br>`is_temp_team_leader` ([services.roles](../components/py/services.roles.md))<br>`only_verification_missing` ([services.pgas_certificate](../components/py/services.pgas_certificate.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`pgas_certificate_eligibility` ([services.pgas_certificate](../components/py/services.pgas_certificate.md))<br>`profile_comments` ([services.profile_completion](../components/py/services.profile_completion.md))<br>`profile_completion` ([services.profile_completion](../components/py/services.profile_completion.md)) |
| Пути CJM | [CJM — Тим-лидер](../journeys/team-leader-web.html) — «Профиль волонтёра»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Профиль» |
| Откуда ведут ссылки | [`account_merge_admin`](account_merge_admin.md), [`complete_profile`](complete_profile.md), [`dashboard`](dashboard.md), [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`event_sheet`](event_sheet.md), [`legacy_migration_group`](legacy_migration_group.md), [`letter_view`](letter_view.md), [`profile_achievements`](profile_achievements.md), [`profile_actualize`](profile_actualize.md), [`profile_admin_edit`](profile_admin_edit.md), [`profile_edit`](profile_edit.md), [`profile_stats`](profile_stats.md), [`role_invitation_detail`](role_invitation_detail.md), [`user_list`](user_list.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`event_list`](event_list.md), [`external_experience_add`](external_experience_add.md), `external_experience_delete`, [`external_experience_edit`](external_experience_edit.md), [`letter_view`](letter_view.md), `letters_download_all`, [`personal_qr`](personal_qr.md), [`pgas_certificate_issue`](pgas_certificate_issue.md), `pgas_request_verification`, `pgas_unverify_user`, `pgas_verify_user`, [`profile_achievements`](profile_achievements.md), `profile_admin_delete`, [`profile_admin_edit`](profile_admin_edit.md), [`profile_comment_add`](profile_comment_add.md), [`profile_edit`](profile_edit.md), `profile_make_team_leader`, [`profile_stats`](profile_stats.md), [`qr_scanner`](qr_scanner.md), `user_blacklist`, `user_unblacklist`, [`volunteer_wishes`](volunteer_wishes.md) |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
