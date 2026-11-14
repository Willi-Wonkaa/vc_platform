"""Тонкий CRUD отметки через бота: запросы волонтёров и переклички тим-лидеров."""
from django.utils import timezone

from blog.models import CheckinRequest, CheckinRequestMessage, RollCall, RollCallEntry, User
from ._base import logger, actor


def checkin_requests_qs():
    return CheckinRequest.objects.all()


def create_checkin_request(user, shift, kind):
    row = CheckinRequest.objects.create(user=user, shift=shift, kind=kind)
    logger.info('INSERT checkin_requests: id=%s user=%s shift=%s kind=%s', row.pk, user.pk, shift.pk, kind)
    return row


def add_checkin_request_message(request, chat_id, message_id):
    return CheckinRequestMessage.objects.create(request=request, chat_id=str(chat_id), message_id=message_id)


def decide_checkin_request(request, status, operator=None):
    """Зафиксировать решение; сообщения у получателей перепишет цикл бота (messages_synced=False)."""
    request.status = status
    request.decided_at = timezone.now()
    request.decided_by = operator
    request.messages_synced = False
    request.save(update_fields=['status', 'decided_at', 'decided_by', 'messages_synced'])
    logger.info('UPDATE checkin_requests: id=%s status=%s by=%s', request.pk, status, actor(operator))
    return request


def mark_checkin_messages_synced(request):
    CheckinRequest.objects.filter(pk=request.pk).update(messages_synced=True)


def set_checkin_requests_muted(user, muted):
    User.objects.filter(pk=user.pk).update(checkin_requests_muted=muted)
    logger.info('UPDATE users: checkin_requests_muted=%s user=%s', muted, user.pk)


def roll_calls_qs():
    return RollCall.objects.all()


def roll_call_entries_qs():
    return RollCallEntry.objects.all()


def create_roll_call(shift, operator, chat_id, users):
    row = RollCall.objects.create(shift=shift, operator=operator, chat_id=str(chat_id))
    RollCallEntry.objects.bulk_create([RollCallEntry(roll_call=row, user=u) for u in users])
    logger.info('INSERT roll_calls: id=%s shift=%s by=%s people=%s', row.pk, shift.pk, actor(operator), len(users))
    return row


def save_roll_call(roll_call, **fields):
    for key, value in fields.items():
        setattr(roll_call, key, value)
    roll_call.save(update_fields=list(fields))


def close_roll_calls(shift, operator):
    """Прежние открытые переклички того же ТЛ по смене больше не обновляются."""
    RollCall.objects.filter(shift=shift, operator=operator, closed_at__isnull=True).update(closed_at=timezone.now())


def save_roll_call_entry(entry, **fields):
    for key, value in fields.items():
        setattr(entry, key, value)
    entry.save(update_fields=list(fields))
