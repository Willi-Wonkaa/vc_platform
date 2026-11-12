"""Доступ к данным: архив удалённых аккаунтов в отдельной БД `archive`.

Правила (кто, на сколько, проверки) — blog/services/account_archive.py. Здесь —
сбор всего, что удалится вместе с аккаунтом (штатный Collector каскадного удаления),
сериализация в архив, удаление, восстановление и очистка.
"""
from django.apps import apps
from django.core import serializers
from django.db import transaction
from django.db.models.deletion import Collector

from blog.models import AccountArchive, User
from ._base import logger, actor


def archive_and_delete_user(user, *, reason, operator, purge_at):
    """Сохранить аккаунт и всё каскадно удаляемое в архив, затем удалить из основной БД."""
    collector = Collector(using='default')
    collector.collect([user])
    objects = [obj for instances in collector.data.values() for obj in instances]
    for qs in collector.fast_deletes:
        objects.extend(qs)
    objects.sort(key=lambda o: 0 if isinstance(o, User) else 1)  # пользователь — первым
    relinks = []
    for (field, _value), batches in collector.field_updates.items():
        for batch in batches:
            for obj in batch:
                relinks.append({'model': obj._meta.label, 'pk': obj.pk, 'field': field.attname,
                                'value': getattr(obj, field.attname)})
    record = AccountArchive.objects.using('archive').create(
        user_id=user.pk, full_name=user.full_name or '', telegram_username=user.telegram_username or '',
        phone=user.phone or '', reason=reason, deleted_by_id=operator.pk if operator else None,
        deleted_by_name=(operator.full_name if operator else '') or '', purge_at=purge_at,
        payload=serializers.serialize('json', objects), relinks=relinks, objects_count=len(objects),
    )
    try:
        with transaction.atomic(using='default'):
            user.delete()
    except Exception:
        AccountArchive.objects.using('archive').filter(pk=record.pk).delete()
        raise
    logger.info('ARCHIVE users: user=%s → account_archive=%s objects=%s by=%s',
                record.user_id, record.pk, len(objects), actor(operator))
    return record


def archived_accounts_qs():
    return AccountArchive.objects.using('archive').all()


def get_archived_account(pk):
    return AccountArchive.objects.using('archive').filter(pk=pk).first()


def restore_archived_user(record, operator=None):
    """Вернуть записи из архива в основную БД (с прежними id) и связи; удалить архив."""
    with transaction.atomic(using='default'):
        for item in serializers.deserialize('json', record.payload):
            item.save()
        for link in record.relinks:
            model = apps.get_model(link['model'])
            model._base_manager.filter(pk=link['pk']).update(**{link['field']: link['value']})
    AccountArchive.objects.using('archive').filter(pk=record.pk).delete()
    logger.info('RESTORE users: user=%s from account_archive=%s by=%s', record.user_id, record.pk, actor(operator))
    return User.objects.get(pk=record.user_id)


def delete_expired_archives(now) -> int:
    expired = AccountArchive.objects.using('archive').filter(purge_at__lte=now)
    count = expired.count()
    if count:
        expired.delete()
        logger.info('DELETE account_archive: %s записей (истёк срок хранения)', count)
    return count
