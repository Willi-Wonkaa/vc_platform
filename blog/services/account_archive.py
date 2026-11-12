"""Удаление аккаунта тех. админом — через архив на 30 дней (решение 2026-11-13).

Аккаунт со всеми данными, удаляемыми вместе с ним, исчезает из основной БД и хранится в
отдельной БД `archive` (data_controller/account_archive.py). «Настройки → Удалённые
аккаунты» (только тех. админ) — список и «Восстановить». Через ARCHIVE_TTL —
окончательное удаление (`purge_expired`: фоновый цикл бота, страница архива).
"""
from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger, actor
from blog.services.roles import is_tech_admin

logger = get_web_logger(__name__)

ARCHIVE_TTL = timedelta(days=30)


def _tech_admin(operator):
    if not is_tech_admin(operator):
        raise PermissionDenied('Удалять и восстанавливать аккаунты может только технический администратор.')


def archive_account(operator, user, reason=''):
    _tech_admin(operator)
    if user.pk == operator.pk:
        raise PermissionDenied('Нельзя удалить собственный аккаунт.')
    dc.logout_user_web_sessions(user)
    record = dc.archive_and_delete_user(user, reason=reason, operator=operator,
                                        purge_at=timezone.now() + ARCHIVE_TTL)
    logger.info('Аккаунт удалён в архив: user=%s by=%s reason=%r', record.user_id, actor(operator), reason)
    return record


def restore_account(operator, archive_id):
    _tech_admin(operator)
    record = dc.get_archived_account(archive_id)
    if record is None:
        raise ValidationError('Записи нет в архиве — возможно, её уже восстановили или срок хранения истёк.')
    try:
        user = dc.restore_archived_user(record, operator)
    except IntegrityError as error:
        raise ValidationError('Восстановить нельзя: Telegram или логин этого человека уже занят другим '
                              'аккаунтом (он мог зарегистрироваться заново). Сначала разберитесь с ним.') from error
    from blog.services.stats import recalc_user_aggregates
    recalc_user_aggregates(user)
    return user


def archived_accounts():
    return list(dc.archived_accounts_qs())


def purge_expired(now=None) -> int:
    return dc.delete_expired_archives(now or timezone.now())
