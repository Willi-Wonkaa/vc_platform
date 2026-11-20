"""Сервисы бота: домен «outbox». Часть пакета tg_bot.services (см. README.md).

Инфраструктура очередей бота: исходящие сообщения (BotOutbox) и отложенное
снятие inline-кнопок (PendingButtonRemoval).

Синхронные функции; хендлеры (async) зовут их через sync_to_async. Доступ к
данным — через data_controller (dc). Общие импорты — из ._common.
"""
from ._common import *  # noqa: F401,F403


BUTTON_TTL_SECONDS = 300  # 5 минут — inline-кнопки "остывают" (tg-bot.md §0.2)

def schedule_button_removal(chat_id, message_id: int):
    """Ставит в очередь снятие inline-клавиатуры сообщения через `BUTTON_TTL_SECONDS`.
    Вызывается сразу после отправки любого сообщения с inline-кнопками, срок жизни
    которых ограничен (подать заявку, одобрить/резерв, оценка меро и т.п.) — чтобы
    пользователь не мог нажать на кнопку многомесячной давности с уже неактуальным
    состоянием. Обходчик — `tg_bot/notifier.py::_process_button_removals`."""
    close_old_connections()
    dc.create_button_removal(chat_id, message_id, timezone.now() + timedelta(seconds=BUTTON_TTL_SECONDS))

def fetch_due_button_removals(batch: int = 50) -> list:
    close_old_connections()
    return dc.fetch_due_button_removals(batch)

def delete_button_removal(removal_id: int):
    close_old_connections()
    dc.delete_button_removal(removal_id)

MAX_ATTEMPTS = 5

HARD_BAN_ERROR = 'стоп-лист (REQ-ROLE-005): не отправляется'

def fetch_pending_outbox(batch: int = 20) -> list:
    """Очередные исходящие. Людям из стоп-листа (REQ-ROLE-005) не отправляем: такие
    записи сразу помечаются `failed` и в выдачу не попадают."""
    close_old_connections()
    from blog.services import hard_ban
    items = dc.fetch_pending_outbox(batch, MAX_ATTEMPTS)
    if not items:
        return items
    banned = hard_ban.banned_telegram_ids()
    result = []
    for item in items:
        if str(item.chat_id) in banned:
            item.status, item.last_error = 'failed', HARD_BAN_ERROR
            dc.save_outbox(item, ['status', 'last_error'])
            logger.info('Outbox #%s не отправлен: получатель в стоп-листе', item.id)
            continue
        result.append(item)
    return result

def mark_outbox_sent(outbox_id: int):
    close_old_connections()
    dc.mark_outbox_sent(outbox_id)

def mark_outbox_failed(outbox_id: int, error: str, final: bool = False) -> bool:
    """Ещё одна неудачная попытка. `final` — повторять бессмысленно (бот заблокирован).
    → True, если попытки исчерпаны и запись помечена `failed`."""
    close_old_connections()
    item = dc.get_outbox(outbox_id)
    if not item:
        return False
    item.attempts += 1
    item.last_error = str(error)[:1000]
    if item.attempts >= MAX_ATTEMPTS or final:
        item.status = 'failed'
    dc.save_outbox(item, ['attempts', 'last_error', 'status'])
    return item.status == 'failed'
