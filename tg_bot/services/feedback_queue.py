"""Сервисы бота: домен «feedback_queue». Часть пакета tg_bot.services (см. README.md).

Очередь запросов оценки мероприятия (проактивные сообщения бота).

Синхронные функции; хендлеры (async) зовут их через sync_to_async. Доступ к
данным — через data_controller (dc). Общие импорты — из ._common.
"""
from ._common import *  # noqa: F401,F403


def pending_feedback_requests(delay_hours: float = 3.0) -> list:
    """Участники, кому пора отправить запрос на оценку мероприятия (tg-bot.md §4.6)."""
    close_old_connections()
    cutoff = timezone.now() - timedelta(hours=delay_hours)
    return dc.get_participations_pending_feedback(cutoff)

def due_feedback_requests(delay_hours: float = 3.0) -> list:
    """Кому отправить запрос оценки сейчас: один на пару «человек + мероприятие» (был на
    нескольких сменах — спросим один раз), не тем, кто уже оценил или кого уже спрашивали.
    Пропущенные участия помечаются, чтобы не всплывать снова."""
    from blog.services import hard_ban
    result, seen = [], set()
    banned = None
    for p in pending_feedback_requests(delay_hours):
        if banned is None:
            banned = hard_ban.banned_telegram_ids()
        key = (p.user_id, p.event_day.event_id)
        # Стоп-лист (REQ-ROLE-005): не спрашиваем — помечаем, чтобы не всплывало снова.
        if (str(p.user.telegram_id) in banned or key in seen or dc.has_feedback(*key)
                or dc.feedback_requested_for_event(*key)):
            dc.mark_feedback_requested(p)
            continue
        seen.add(key)
        result.append(p)
    return result


def mark_feedback_requested(participation_id: int):
    close_old_connections()
    participation = dc.get_participation_by_id(participation_id)
    if participation:
        dc.mark_feedback_requested(participation)
