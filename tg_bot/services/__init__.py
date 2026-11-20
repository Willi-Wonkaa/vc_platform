"""Пакет сервис-слоя бота (распил бывшего tg_bot/services.py).

Фасад: хендлеры делают `from tg_bot import services` и `services.<func>` — все имена
реэкспортируются здесь из доменных модулей. Карта «домен → функции» — в README.md.
"""
from .qr_attendance import qr_png_for_telegram, qr_photo_for_telegram, remember_qr_file_id  # noqa: F401
from .users import (  # noqa: F401
    get_or_create_user, record_bot_pd_consent, get_user_by_telegram, get_user, is_guest, complete_registration,
    update_profile, toggle_subscription, toggle_application_notifications, recognize_by_telegram,
    confirm_recognized_account, user_role_label, user_is_team_leader, user_is_manager,
    LOGIN_RE, validate_login, MIN_PASSWORD_LENGTH, current_web_login, validate_password, set_web_credentials, user_stats,
)
from .web_auth import (  # noqa: F401
    issue_web_login_link, verify_token_requester, confirm_telegram_verification, reject_telegram_verification,
    apply_registration_credentials,
)
from .events import (  # noqa: F401
    open_event_groups, function_card, overlap_warning,
    open_events, event_open_shifts, team_leader_events, active_events_with_organizers,
    unpublished_events, publish_event_from_bot, broadcastable_events, broadcast_event_from_bot,
)
from .pool import pool_events, pool_event, submit_pool_request, cancel_pool_request, pool_request_title  # noqa: F401
from .applications import (  # noqa: F401
    apply_to_event, my_active_applications, my_shift_choices, get_own_application, application_cancel_eligibility,
    cancel_own_application, own_application_shift_choices, edit_own_application, submit_feedback, event_pending_applications,
    request_feedback_comment, cancel_feedback_comment, save_pending_feedback_comment,
    process_application_decision, process_application_shift_decision, application_shifts_for_decision, process_all_applications,
    event_ready_for_attendance, mark_all_attended, attendance_web_link, all_applications,
    notify_manager_processed_application,
)
from .volunteer_wishes import (  # noqa: F401
    can_add_volunteer_wishes, add_volunteer_wishes, undo_volunteer_wishes,
    volunteer_wishes_summary, volunteer_wishes_web_link, new_batch_id,
)
from .comments import (  # noqa: F401
    add_user_comment,
)
from .feedback_queue import (  # noqa: F401
    pending_feedback_requests, mark_feedback_requested, due_feedback_requests,
    planned_feedback_requests, FEEDBACK_DELAY_HOURS,
)
from .outbox import (  # noqa: F401
    BUTTON_TTL_SECONDS, schedule_button_removal, fetch_due_button_removals, delete_button_removal,
    MAX_ATTEMPTS, fetch_pending_outbox, mark_outbox_sent, mark_outbox_failed,
)
