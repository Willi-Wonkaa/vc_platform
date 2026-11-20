"""Единый слой доступа к данным (фасад пакета).

Исторически это был один файл `data_controller.py`; теперь — пакет, разбитый по
доменам, но **публичный контракт сохранён**: весь код продолжает импортировать
`from data_base.data_controller import get_user_by_telegram_id` и т.п. — эти имена
реэкспортируются здесь.

Правила слоя (см. `README.md` рядом, `documentation/agent-workflow.md §5`,
`coding-principles.md §1`):
  - Единая точка доступа к данным для бота и веб-аутентификации.
  - Только тонкий CRUD + простые фильтры; бизнес-логика — в `blog/services/*`.
  - Каждая ИЗМЕНЯЮЩАЯ функция пишет аудит в канал `vc.db` (→ `logs/db.log`).

Карта модулей:
  - `users`        — пользователи, роли (менеджер/тим-лидер), матчинг/дозаполнение
  - `orgs`         — организации, организаторы, связи, локации
  - `events`       — мероприятия, смены, категории, staff, публикация, рассылка
  - `applications` — заявки, привязка смен, участия (явка), запросы фидбека
  - `requirements` — требования меро, привязка, исключения по юзерам
  - `reference`    — фидбек, комментарии, чарн, сезоны, константы
  - `querysets`    — ленивые `*_qs()` для отчётов + скаляры (get_current_season)
  - `_base`        — логгер, generic-функции (get_full_table / create_record_generic)
"""
from ._base import get_full_table, create_record_generic, TABLE_MODEL_MAP  # noqa: F401
from .appearance import save_user_appearance  # noqa: F401
from .event_groups import event_groups_qs, save_event_group  # noqa: F401
from .application_pool import (  # noqa: F401
    pool_requests_qs, pool_days_qs, get_pool_day, get_active_pool_request, pool_open_shifts_qs,
    save_pool_request, cancel_pool_request, mark_pool_day_taken, release_pool_day,
)
from .volunteer_wishes import (  # noqa: F401
    volunteer_wishes_qs, get_volunteer_wish, create_volunteer_wish, update_volunteer_wish,
    set_volunteer_wish_taken, delete_volunteer_wishes,
)
from .role_invitations import role_invitations_qs, role_invitation_uses_qs, create_role_invitation, record_role_invitation_use, revoke_role_invitation  # noqa: F401
from .legacy_import import (  # noqa: F401
    legacy_identities_qs, legacy_shifts_qs, create_legacy_identity, create_legacy_group,
    create_legacy_position, create_legacy_shift, ensure_legacy_application, ensure_legacy_comment, ensure_legacy_participation,
    complete_legacy_user, ensure_legacy_decision,
)
from .legacy_migration import (  # noqa: F401
    create_library_fap, attach_fap_document, save_fap_plan, migration_jobs_qs, create_migration_job, save_migration_job,
    delete_users_created_by_job, delete_legacy_base_rows, delete_job_profile_notes,
    position_templates_qs, ensure_position_template, delete_position_template, legacy_bases_qs,
    legacy_base_columns_qs, legacy_base_people_qs, create_legacy_base, create_legacy_base_column,
    save_legacy_column, release_legacy_column, release_group_migration, mark_base_people_loaded, record_legacy_base_person, fap_documents_qs,
    create_fap_document, mark_fap_applied, legacy_value_mappings_qs, save_value_mapping,
    legacy_loaded_cells_qs, record_loaded_cell, delete_loaded_cell, set_participation_hours,
    delete_legacy_participation, unlink_legacy_application_shift, ensure_event_team_lead, delete_event_staff,
    create_unknown_time_shift, profile_conflicts_qs, create_profile_conflict, resolve_profile_conflict,
    update_user_profile_fields,
)
from .event_sheets import (  # noqa: F401
    event_directions_qs, sheet_positions_qs, sheet_days_qs, sheet_shifts_qs,
    sheet_leaders_qs, zone_responsibles_qs, event_sheet_links_qs, google_sheets_connection,
    save_google_sheets_connection, save_event_sheet_link, save_sheet_direction,
    save_sheet_position, save_sheet_day, save_sheet_shift, sync_sheet_staff,
    bind_sheet_leader_record, delete_sheet_shift_records, delete_sheet_position_records,
    delete_empty_sheet_days, refresh_sheet_leader_staff, delete_unused_sheet_directions, consolidate_sheet_directions,
    create_event_function,
)
from .shift_roles import apply_group_dobro_link, apply_group_letter, set_decision_role  # noqa: F401
from .qr_attendance import (  # noqa: F401
    user_qr, save_qr_tg_file, user_from_qr, scanner_grants_qs, create_scanner_grant, revoke_scanner_grant,
    shift_attendance_qs, create_shift_entry, save_shift_exit, save_qr_participation,
    shift_meals_qs, event_badges_qs, issue_shift_meal, issue_event_badge,
    save_shift_attendance, revoke_shift_meal, revoke_event_badge,
    shift_meal_slots_qs, default_meal_slot, create_meal_slot, save_meal_slot_position, delete_meal_slot,
)
from .auth_tokens import (  # noqa: F401
    invalidate_user_auth_tokens, create_auth_token, get_auth_token,
    invalidate_user_verify_tokens, create_verify_token, get_verify_token,
    get_user_by_telegram_id_excluding, logout_user_web_sessions,
    create_pending_credentials, get_pending_credentials, use_pending_credentials, find_web_login_users,
)
from .reminders import (  # noqa: F401
    approved_shift_decisions_starting_between, shift_reminder_kinds, team_lead_shifts_starting_between,
    create_shift_reminder, create_user_consent, birthday_notice_exists, create_birthday_notice,
    create_dobro_hours_notice, save_dobro_hours_logged,
)
from .hq import hq_qs, create_hq, delete_hq  # noqa: F401
from .bot_queue import (  # noqa: F401
    create_outbox, fetch_pending_outbox, mark_outbox_sent, get_outbox, save_outbox,
    outbox_items, set_outbox_send_after, cancel_outbox,
    create_button_removal, fetch_due_button_removals, delete_button_removal,
)
from .analytics import (  # noqa: F401
    touch_web_session, get_web_session, get_or_create_web_session, create_web_page_view,
    set_page_view_duration, set_page_view_load_ms, create_button_click,
    create_bot_session_ping, downtimes_since, create_downtime, delete_downtime,
)
from .event_groups import (  # noqa: F401
    archived_event_groups_qs, get_archived_event_group, set_event_group_archived,
    archived_group_participant_ids, delete_event_group_completely,
)
from .applications import (  # noqa: F401
    unnotified_reserve_decisions, mark_reserve_notified, remove_application_shift,
    user_overlapping_decisions, set_auto_reserved, release_auto_reserved_by, update_shift_decision_fields,
    set_shift_chat_link, approved_shift_decisions,
)
from .events import publish_events, open_shifts_recruitment, close_shifts_recruitment, mark_event_finished  # noqa: F401
from .event_sheets import create_group_function_event, save_function_shift, users_by_full_name  # noqa: F401
from .account_archive import (  # noqa: F401
    archive_and_delete_user, archived_accounts_qs, get_archived_account,
    restore_archived_user, delete_expired_archives,
)
from .account_merge import users_by_telegram_username, merge_user_into, fold_record, clean_telegram_username, user_history_size  # noqa: F401
from .users import (  # noqa: F401
    create_user, get_users, upsert_service_user,
    get_user_by_telegram_id, get_user_by_id, get_user_by_login, is_login_taken,
    get_or_create_user_by_telegram_id, update_user_fields,
    set_user_status, set_user_verification,
    sync_user_from_applications, find_candidate_user_by_telegram,
    create_manager, get_managers,
    create_team_leader, get_team_leaders,
    role_qs, create_role, revoke_roles, has_active_role, reset_all_season_counters,
)
from .orgs import (  # noqa: F401
    create_organization, get_organizations, get_organization_by_id,
    create_organizer, get_organizers,
    link_organizer_to_organization, get_organizer_links,
    organizers_for_organization, organizations_for_organizer,
    sync_organization_organizers, sync_organizer_organizations,
    create_organizer_interaction, get_organizer_interactions,
    create_location, get_locations,
)
from .events import (  # noqa: F401
    create_event_category, get_event_categories, set_function_default_categories, set_event_function,
    create_event_perk, get_event_perks,
    create_event, get_events, get_open_events, get_active_events,
    get_unpublished_events, publish_event, get_broadcastable_events, mark_event_broadcast_sent,
    create_dobro_ru_shared_link,
    add_category_to_event, get_event_categories_map,
    add_perk_to_event, get_event_perks_map,
    create_event_shift, get_event_shifts,
    assign_staff_to_event, get_event_staff,
    get_event_by_id,
    active_team_leader_users_qs, active_manager_users_qs,
    events_open_for_application_qs, events_with_open_shifts,
    event_categories_for_event, event_perks_for_event, event_requirements_for_event, event_staff_users,
    organizer_organization_link_pairs,
    sync_event_categories, sync_event_perks, sync_event_requirements,
    prune_event_staff, add_event_staff, prune_event_manager,
    has_active_team_leader_role, create_team_leader_role,
    get_or_create_organizer_organization_link,
)
from .applications import (  # noqa: F401
    create_application, set_application_shifts, get_applications, get_user_active_applications,
    count_applications, count_events_with_open_recruitment,
    get_user_application_for_event, update_application_status,
    get_application_by_id, get_own_application, get_shift_by_id, get_shifts_by_ids,
    get_participation_by_id, create_application_change_log,
    ensure_shift_decision, set_shift_decision, find_matching_user,
    get_or_create_participation, delete_participations,
    create_participation, get_participations, update_participation_status,
    mark_dobro_ru_logged,
    get_participations_pending_feedback, mark_feedback_requested,
)
from .requirements import (  # noqa: F401
    create_requirement, get_requirements,
    add_requirement_to_event, get_event_requirements_map,
    create_user_exception, get_user_exceptions, user_has_requirement_exception,
)
from .reference import (  # noqa: F401
    create_churn_history, get_churn_history, create_churn_log, resolve_incidents,
    create_incident, resolve_incident_by_id,
    create_user_comment, get_user_comments,
    create_feedback, get_feedbacks, has_feedback, update_feedback_comment,
    get_own_feedback, set_feedback_comment_request, open_comment_feedback, save_feedback_comment,
    feedback_requested_for_event,
    create_season, get_seasons,
    get_const, get_all_consts, get_or_create_pgas_template,
)
from .letters import (  # noqa: F401
    letter_templates_qs, get_letter_template_by_id, create_letter_template,
    set_letter_background, set_letter_fields, update_letter_template_title,
    delete_letter_template,
    letter_fonts_qs, get_letter_fonts, get_letter_font_by_id, get_letter_font_by_name,
    create_letter_font, delete_letter_font,
)
from .achievements import (  # noqa: F401
    achievement_definitions_qs, get_active_definitions, get_definition_by_code,
    create_definition, upsert_definition, delete_definition_by_code,
    user_achievements_qs, get_user_achievements,
    has_user_achievement, grant_achievement, recompute_achievement_stat,
    get_achievement_stats_map, count_stats_denominator,
)
from .querysets import (  # noqa: F401
    events_qs, event_shifts_qs, participations_qs, applications_qs, application_shift_decisions_qs,
    event_staff_qs, users_qs, users_ranked_qs, feedbacks_qs, managers_qs, team_leaders_qs,
    dobro_ru_shared_links_qs, get_current_season,
    locations_qs, organizations_qs, organizers_qs, event_categories_qs, event_functions_qs, event_perks_qs, requirements_qs,
    seasons_qs, user_requirement_exceptions_qs, incidents_qs, churn_history_qs,
    application_change_logs_qs, user_comments_qs, organizer_interactions_qs,
    web_sessions_qs, web_page_views_qs, button_click_events_qs, bot_session_pings_qs,
    event_category_maps_qs,
)

# Публичный контракт слоя — тот же, что был у монолитного data_controller.py.
__all__ = [
    'pool_requests_qs', 'pool_days_qs', 'get_pool_day', 'get_active_pool_request', 'pool_open_shifts_qs',
    'save_pool_request', 'cancel_pool_request', 'mark_pool_day_taken', 'release_pool_day',
    'volunteer_wishes_qs', 'get_volunteer_wish', 'create_volunteer_wish', 'update_volunteer_wish',
    'set_volunteer_wish_taken', 'delete_volunteer_wishes',
    'legacy_identities_qs', 'legacy_shifts_qs', 'create_legacy_identity', 'create_legacy_group',
    'create_legacy_position', 'create_legacy_shift', 'ensure_legacy_application', 'ensure_legacy_comment', 'ensure_legacy_participation',
    'complete_legacy_user', 'ensure_legacy_decision', 'create_event_function',
    'create_library_fap', 'attach_fap_document', 'save_fap_plan', 'migration_jobs_qs', 'create_migration_job', 'save_migration_job',
    'delete_users_created_by_job', 'delete_legacy_base_rows', 'delete_job_profile_notes',
    'position_templates_qs', 'ensure_position_template', 'delete_position_template', 'legacy_bases_qs', 'legacy_base_columns_qs', 'legacy_base_people_qs', 'create_legacy_base', 'create_legacy_base_column', 'save_legacy_column', 'release_legacy_column', 'release_group_migration', 'mark_base_people_loaded', 'record_legacy_base_person', 'fap_documents_qs', 'create_fap_document', 'mark_fap_applied', 'legacy_value_mappings_qs', 'save_value_mapping', 'legacy_loaded_cells_qs', 'record_loaded_cell', 'delete_loaded_cell', 'set_participation_hours', 'delete_legacy_participation', 'unlink_legacy_application_shift', 'ensure_event_team_lead', 'delete_event_staff', 'create_unknown_time_shift', 'profile_conflicts_qs', 'create_profile_conflict', 'resolve_profile_conflict', 'update_user_profile_fields',
    'role_invitation_uses_qs',
    'user_qr', 'save_qr_tg_file', 'user_from_qr', 'scanner_grants_qs', 'create_scanner_grant', 'revoke_scanner_grant',
    'shift_attendance_qs', 'create_shift_entry', 'save_shift_exit', 'save_qr_participation',
    'shift_meals_qs', 'event_badges_qs', 'issue_shift_meal', 'issue_event_badge',
    'save_shift_attendance', 'revoke_shift_meal', 'revoke_event_badge',
    'shift_meal_slots_qs', 'default_meal_slot', 'create_meal_slot', 'save_meal_slot_position', 'delete_meal_slot',
    'event_groups_qs', 'save_event_group',
    'apply_group_dobro_link', 'apply_group_letter', 'set_decision_role',
    'create_user', 'get_users', 'upsert_service_user',
    'get_user_by_telegram_id', 'get_user_by_id', 'get_user_by_login', 'is_login_taken',
    'get_or_create_user_by_telegram_id', 'update_user_fields',
    'set_user_status', 'set_user_verification',
    'sync_user_from_applications', 'find_candidate_user_by_telegram',
    'create_manager', 'get_managers',
    'create_team_leader', 'get_team_leaders',
    'role_qs', 'create_role', 'revoke_roles', 'has_active_role', 'reset_all_season_counters',
    'create_organization', 'get_organizations', 'get_organization_by_id',
    'create_organizer', 'get_organizers',
    'link_organizer_to_organization', 'get_organizer_links',
    'organizers_for_organization', 'organizations_for_organizer',
    'sync_organization_organizers', 'sync_organizer_organizations',
    'create_organizer_interaction', 'get_organizer_interactions',
    'create_location', 'get_locations',
    'create_event_category', 'get_event_categories', 'set_function_default_categories', 'set_event_function',
    'create_event_perk', 'get_event_perks',
    'create_event', 'get_events', 'get_open_events', 'get_active_events',
    'get_unpublished_events', 'publish_event', 'get_broadcastable_events', 'mark_event_broadcast_sent',
    'create_dobro_ru_shared_link',
    'add_category_to_event', 'get_event_categories_map',
    'add_perk_to_event', 'get_event_perks_map',
    'create_event_shift', 'get_event_shifts',
    'assign_staff_to_event', 'get_event_staff',
    'active_team_leader_users_qs', 'active_manager_users_qs',
    'events_open_for_application_qs', 'events_with_open_shifts',
    'event_categories_for_event', 'event_perks_for_event', 'event_requirements_for_event', 'event_staff_users',
    'organizer_organization_link_pairs',
    'sync_event_categories', 'sync_event_perks', 'sync_event_requirements',
    'prune_event_staff', 'add_event_staff', 'prune_event_manager',
    'has_active_team_leader_role', 'create_team_leader_role',
    'get_or_create_organizer_organization_link',
    'create_application', 'set_application_shifts', 'get_applications', 'get_user_active_applications',
    'count_applications', 'count_events_with_open_recruitment',
    'get_user_application_for_event', 'update_application_status',
    'get_application_by_id', 'get_own_application', 'get_shift_by_id', 'get_shifts_by_ids',
    'get_participation_by_id', 'create_application_change_log',
    'ensure_shift_decision', 'set_shift_decision', 'find_matching_user',
    'get_or_create_participation', 'delete_participations',
    'create_participation', 'get_participations', 'update_participation_status',
    'mark_dobro_ru_logged',
    'get_participations_pending_feedback', 'mark_feedback_requested',
    'create_churn_history', 'get_churn_history', 'create_churn_log', 'resolve_incidents',
    'create_incident', 'resolve_incident_by_id',
    'create_user_comment', 'get_user_comments',
    'create_feedback', 'get_feedbacks', 'has_feedback', 'update_feedback_comment',
    'get_own_feedback', 'set_feedback_comment_request', 'open_comment_feedback', 'save_feedback_comment',
    'feedback_requested_for_event',
    'create_requirement', 'get_requirements',
    'add_requirement_to_event', 'get_event_requirements_map',
    'create_user_exception', 'get_user_exceptions', 'user_has_requirement_exception',
    'create_season', 'get_seasons',
    'get_const', 'get_all_consts', 'get_or_create_pgas_template',
    'letter_templates_qs', 'get_letter_template_by_id', 'create_letter_template',
    'set_letter_background', 'set_letter_fields', 'update_letter_template_title',
    'delete_letter_template',
    'letter_fonts_qs', 'get_letter_fonts', 'get_letter_font_by_id', 'get_letter_font_by_name',
    'create_letter_font', 'delete_letter_font',
    # Базовые queryset'ы для аналитики (отчёты) + скалярные срезы.
    'events_qs', 'event_shifts_qs', 'participations_qs', 'applications_qs', 'application_shift_decisions_qs',
    'event_staff_qs', 'users_qs', 'users_ranked_qs', 'feedbacks_qs', 'managers_qs', 'team_leaders_qs',
    'dobro_ru_shared_links_qs', 'get_current_season', 'get_event_by_id',
    'locations_qs', 'organizations_qs', 'organizers_qs', 'event_categories_qs', 'event_functions_qs', 'event_category_maps_qs', 'event_perks_qs', 'requirements_qs',
    'seasons_qs', 'user_requirement_exceptions_qs', 'incidents_qs', 'churn_history_qs',
    'application_change_logs_qs', 'user_comments_qs', 'organizer_interactions_qs',
    'web_sessions_qs', 'web_page_views_qs', 'button_click_events_qs', 'bot_session_pings_qs',
    'achievement_definitions_qs', 'get_active_definitions', 'get_definition_by_code',
    'create_definition', 'upsert_definition', 'delete_definition_by_code',
    'user_achievements_qs', 'get_user_achievements',
    'has_user_achievement', 'grant_achievement', 'recompute_achievement_stat',
    'get_achievement_stats_map', 'count_stats_denominator',
    'get_full_table', 'create_record_generic', 'save_user_appearance',
    'invalidate_user_auth_tokens', 'create_auth_token', 'get_auth_token',
    'invalidate_user_verify_tokens', 'create_verify_token', 'get_verify_token',
    'get_user_by_telegram_id_excluding', 'logout_user_web_sessions',
    'create_pending_credentials', 'get_pending_credentials', 'use_pending_credentials', 'find_web_login_users',
    'users_by_telegram_username', 'merge_user_into', 'fold_record',
    'create_group_function_event', 'save_function_shift', 'users_by_full_name',
    'archive_and_delete_user', 'archived_accounts_qs', 'get_archived_account',
    'restore_archived_user', 'delete_expired_archives', 'clean_telegram_username', 'user_history_size',
    'unnotified_reserve_decisions', 'mark_reserve_notified', 'remove_application_shift',
    'user_overlapping_decisions', 'set_auto_reserved', 'release_auto_reserved_by', 'update_shift_decision_fields',
    'set_shift_chat_link', 'approved_shift_decisions',
    'publish_events', 'open_shifts_recruitment', 'close_shifts_recruitment', 'mark_event_finished',
    'archived_event_groups_qs', 'get_archived_event_group', 'set_event_group_archived',
    'archived_group_participant_ids', 'delete_event_group_completely',
    'approved_shift_decisions_starting_between', 'shift_reminder_kinds', 'team_lead_shifts_starting_between',
    'create_shift_reminder', 'create_user_consent',
    'create_outbox', 'fetch_pending_outbox', 'mark_outbox_sent', 'get_outbox', 'save_outbox',
    'outbox_items', 'set_outbox_send_after', 'cancel_outbox',
    'create_button_removal', 'fetch_due_button_removals', 'delete_button_removal',
    'touch_web_session', 'get_web_session', 'get_or_create_web_session', 'create_web_page_view',
    'set_page_view_duration', 'set_page_view_load_ms', 'create_button_click',
    'create_bot_session_ping', 'downtimes_since', 'create_downtime', 'delete_downtime',
]

# Технический бот (ops_bot, 2026-11-13).
from .ops import (  # noqa: F401,E402
    ops_subscribers_qs, get_ops_subscriber, save_ops_subscriber, set_ops_topic, create_ops_event,
    pending_ops_events, mark_ops_events_sent, ops_events_qs, create_interaction, interactions_after,
    touch_web_ip, user_web_ips,
    last_interaction_id, user_interactions, load_stats, find_users, get_user,
    ops_subscriber_by_username, bind_ops_subscriber, allow_ops_username, deny_ops_username, recent_users,
    recent_users_count, user_presence_facts,
)
__all__ += [
    'ops_subscribers_qs', 'get_ops_subscriber', 'save_ops_subscriber', 'set_ops_topic', 'create_ops_event',
    'pending_ops_events', 'mark_ops_events_sent', 'ops_events_qs', 'create_interaction', 'interactions_after',
    'touch_web_ip', 'user_web_ips',
    'last_interaction_id', 'user_interactions', 'load_stats', 'find_users', 'get_user',
    'ops_subscriber_by_username', 'bind_ops_subscriber', 'allow_ops_username', 'deny_ops_username', 'recent_users',
    'recent_users_count', 'user_presence_facts',
]
from .checkin import (  # noqa: F401
    checkin_requests_qs, create_checkin_request, add_checkin_request_message, decide_checkin_request,
    mark_checkin_messages_synced, set_checkin_requests_muted, roll_calls_qs, roll_call_entries_qs,
    create_roll_call, save_roll_call, close_roll_calls, save_roll_call_entry,
)
from .stars import volunteer_stars_qs, create_volunteer_star, delete_volunteer_star  # noqa: F401

# Граф пользовательских путей (REQ-STAT-002/003).
from .journey import (  # noqa: F401
    interactions_since, get_journey_cursor, set_journey_cursor, last_journey_step, create_journey_steps,
    journey_steps_without_role, set_journey_steps_role, journey_steps_rows, person_journey_steps,
    journey_atomic, user_by_pk,
)
__all__ += [
    'interactions_since', 'get_journey_cursor', 'set_journey_cursor', 'last_journey_step',
    'create_journey_steps', 'journey_steps_without_role', 'set_journey_steps_role', 'journey_steps_rows',
    'person_journey_steps', 'journey_atomic', 'user_by_pk',
]

# Мониторинг портов прода с тестового стенда (REQ-ADM-003).
from .port_health import (port_checks_qs, create_port_checks, delete_port_checks_before,  # noqa: F401
                          recent_port_checks, last_port_alert, port_down_since)
__all__ += ['port_checks_qs', 'create_port_checks', 'delete_port_checks_before',
            'recent_port_checks', 'last_port_alert', 'port_down_since']

# Стоп-лист «не работаем с …» (REQ-ROLE-005).
from .hard_ban import (  # noqa: F401
    hard_bans_qs, get_hard_ban, find_hard_bans, hard_ban_usernames, hard_banned_telegram_ids,
    create_hard_ban, update_hard_ban, delete_hard_ban,
)
__all__ += [
    'hard_bans_qs', 'get_hard_ban', 'find_hard_bans', 'hard_ban_usernames', 'hard_banned_telegram_ids',
    'create_hard_ban', 'update_hard_ban', 'delete_hard_ban',
]
