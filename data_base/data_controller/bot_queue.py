"""Доступ к данным: инфраструктура очередей бота — исходящие сообщения (`BotOutbox`)
и отложенное снятие inline-кнопок (`PendingButtonRemoval`).

Это не бизнес-данные ВЦ, а транспорт уведомлений; вынесено в контроллер, чтобы весь
доступ к БД (для будущего логирования) был в одном слое.
"""
from typing import Optional, List

from django.db.models import Q
from django.utils import timezone

from blog.models import BotOutbox, PendingButtonRemoval

from ._base import logger, actor


# --- Исходящие сообщения (веб-процесс кладёт, процесс бота разбирает) ---
def create_outbox(chat_id, text: str, apply_event=None, *, kind: str = '', send_after=None,
                  rating_event=None, created_by=None) -> BotOutbox:
    item = BotOutbox.objects.create(
        chat_id=str(chat_id), text=text, apply_event=apply_event, kind=kind or '',
        send_after=send_after, rating_event=rating_event, created_by=created_by,
    )
    if created_by is not None:
        logger.info('INSERT bot_outbox: #%s chat=%s kind=%s send_after=%s by %s',
                    item.pk, item.chat_id, item.kind, send_after, actor(created_by))
    return item


def fetch_pending_outbox(batch: int, max_attempts: int) -> List[BotOutbox]:
    """Ожидающие, у которых наступил срок `send_after` (пустой срок — сразу)."""
    return list(
        BotOutbox.objects.filter(status='pending', attempts__lt=max_attempts)
        .filter(Q(send_after__isnull=True) | Q(send_after__lte=timezone.now()))
        .order_by('created_at')[:batch]
    )


def outbox_items(statuses, since=None) -> List[BotOutbox]:
    """Записи очереди с данными статусами (для «Очереди оповещений», REQ-ADM-004);
    `since` — только созданные/отправленные не раньше этого момента."""
    qs = BotOutbox.objects.filter(status__in=list(statuses)).select_related('created_by')
    if since is not None:
        qs = qs.filter(Q(created_at__gte=since) | Q(sent_at__gte=since))
    return list(qs.order_by('created_at'))


def set_outbox_send_after(outbox_id: int, when, by=None) -> bool:
    """Новый срок ожидающей записи. True — запись была ожидающей и срок изменён."""
    changed = BotOutbox.objects.filter(pk=outbox_id, status='pending').update(send_after=when)
    if changed:
        logger.info('UPDATE bot_outbox: #%s send_after=%s by %s', outbox_id, when, actor(by) if by else '-')
    return bool(changed)


def cancel_outbox(outbox_id: int, by=None) -> bool:
    """Отменить ожидающую запись (диспетчер её не отправит). True — отменена."""
    changed = BotOutbox.objects.filter(pk=outbox_id, status='pending').update(status='cancelled')
    if changed:
        logger.info('UPDATE bot_outbox: #%s cancelled by %s', outbox_id, actor(by) if by else '-')
    return bool(changed)


def mark_outbox_sent(outbox_id: int) -> None:
    BotOutbox.objects.filter(pk=outbox_id).update(status='sent', sent_at=timezone.now())


def get_outbox(outbox_id: int) -> Optional[BotOutbox]:
    return BotOutbox.objects.filter(pk=outbox_id).first()


def save_outbox(item: BotOutbox, update_fields) -> None:
    """Сохраняет изменённые поля записи outbox (счётчик попыток/статус/ошибка).
    Бизнес-правило «после N попыток → failed» остаётся в сервисе бота."""
    item.save(update_fields=list(update_fields))


# --- Отложенное снятие inline-кнопок («остывание» через TTL) ---
def create_button_removal(chat_id, message_id: int, remove_at) -> PendingButtonRemoval:
    return PendingButtonRemoval.objects.create(chat_id=str(chat_id), message_id=message_id, remove_at=remove_at)


def fetch_due_button_removals(batch: int) -> List[PendingButtonRemoval]:
    return list(
        PendingButtonRemoval.objects.filter(remove_at__lte=timezone.now()).order_by('remove_at')[:batch]
    )


def delete_button_removal(removal_id: int) -> None:
    PendingButtonRemoval.objects.filter(pk=removal_id).delete()
