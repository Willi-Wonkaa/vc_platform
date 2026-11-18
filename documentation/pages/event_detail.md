# /events/<int:event_id>/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_detail` → `/events/<int:event_id>/` |
| Вьюха | `blog.views.events.event_detail` (`blog/views/events.py:284`) |
| Шаблоны | `blog/event_detail.html` |
| Доступ | `login_required`, `can_process_applications`, `can_view_event_staff_data`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `age_of` ([services.requirements](../components/py/services.requirements.md))<br>`application_shift_decisions_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`applications_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`can_view_event_staff_data` ([services.roles](../components/py/services.roles.md))<br>`ensure_shift_decisions` ([services.applications](../components/py/services.applications.md))<br>`event_categories_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`event_closing_checklist` ([services.applications](../components/py/services.applications.md))<br>`event_perks_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`overlap_notes` ([services.shift_overlaps](../components/py/services.shift_overlaps.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`position_handouts` ([services.handouts](../components/py/services.handouts.md))<br>`presence_stats` ([services.handouts](../components/py/services.handouts.md))<br>`requirements_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`role_options` ([services.shift_roles](../components/py/services.shift_roles.md))<br>`role_stats` ([services.shift_roles](../components/py/services.shift_roles.md))<br>`star_counts` ([services.stars](../components/py/services.stars.md))<br>`sync_team_leads` ([services.shift_roles](../components/py/services.shift_roles.md))<br>`volunteer_stars_qs` ([data_controller.stars](../components/py/data_controller.stars.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Идёт набор»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Карточка мероприятия» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_close`](event_close.md), [`event_group_detail`](event_group_detail.md), [`import_preview`](import_preview.md), [`legacy_migration_group`](legacy_migration_group.md), [`organization_detail`](organization_detail.md), [`organizer_detail`](organizer_detail.md), [`pending_applications`](pending_applications.md), [`profile_detail`](profile_detail.md), [`public_experience`](public_experience.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | [`application_create`](application_create.md), [`application_edit`](application_edit.md), [`application_manual_create`](application_manual_create.md), `application_shift_process`, [`event_application_process_all`](event_application_process_all.md), `event_broadcast`, `event_change_log_mark_read`, [`event_close`](event_close.md), `event_comment_add`, `event_delete`, `event_dobro_toggle`, [`event_edit`](event_edit.md), `event_feedback_add`, [`event_group_detail`](event_group_detail.md), [`event_list`](event_list.md), `event_publish`, `event_reopen`, [`event_shift_add`](event_shift_add.md), `event_shift_delete`, [`event_shift_edit`](event_shift_edit.md), [`import_preview`](import_preview.md), `participation_handout`, `participation_star`, `position_roster_export`, [`profile_detail`](profile_detail.md), `report_event_pdf`, `shift_applications_approve_all`, [`shift_chat_link`](shift_chat_link.md), `shift_decision_role`, `shift_reserve_notify`, `shift_toggle_attendance_confirmed`, `shift_toggle_recruit` |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
