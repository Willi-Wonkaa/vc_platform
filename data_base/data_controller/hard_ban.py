"""Доступ к данным: стоп-лист `HardBan` (REQ-ROLE-005). Только CRUD и простые фильтры;
нормализация ников, матчинг и правила — в `blog/services/hard_ban.py`."""
from django.db.models import Q

from blog.models import HardBan
from ._base import logger, actor


def hard_bans_qs():
    return HardBan.objects.select_related('user', 'added_by')


def get_hard_ban(ban_id):
    return HardBan.objects.filter(pk=ban_id).first()


def find_hard_bans(telegram_id=None, username=None, user=None) -> list:
    """Записи, совпадающие хотя бы по одному признаку (id, ник — без учёта регистра, пользователь)."""
    q = Q(pk__in=[])
    if telegram_id:
        q |= Q(telegram_id=str(telegram_id))
    if username:
        q |= Q(telegram_username__iexact=username)
    if user is not None and getattr(user, 'pk', None):
        q |= Q(user_id=user.pk)
    return list(HardBan.objects.filter(q).select_related('user'))


def hard_ban_usernames(usernames) -> set:
    return set(HardBan.objects.filter(telegram_username__in=list(usernames)).values_list('telegram_username', flat=True))


def hard_banned_telegram_ids() -> set:
    """Все известные telegram_id из стоп-листа: записанные в записи и у связанных пользователей."""
    ids = set()
    for tg_id, user_tg_id in HardBan.objects.values_list('telegram_id', 'user__telegram_id'):
        ids.update(v for v in (tg_id, user_tg_id) if v)
    return ids


def create_hard_ban(telegram_username, note='', added_by=None, user=None, telegram_id='') -> HardBan:
    ban = HardBan.objects.create(telegram_username=telegram_username, note=note or '', added_by=added_by,
                                 user=user, telegram_id=telegram_id or '')
    logger.info('INSERT hard_bans: %s добавил @%s (id=%s, user=%s)', actor(added_by), telegram_username,
                ban.pk, getattr(user, 'pk', None))
    return ban


def update_hard_ban(ban: HardBan, fields: list) -> None:
    ban.save(update_fields=fields)
    if fields != ['last_replied_at']:  # антиспам-отметку бота не шумим в аудит
        logger.info('UPDATE hard_bans: @%s (id=%s) поля %s', ban.telegram_username, ban.pk, ', '.join(fields))


def delete_hard_ban(ban: HardBan, by=None) -> None:
    logger.info('DELETE hard_bans: %s убрал @%s (id=%s)', actor(by), ban.telegram_username, ban.pk)
    ban.delete()
