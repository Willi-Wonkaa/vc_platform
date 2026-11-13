"""Доступ к данным: объединение аккаунтов (веб-регистрация → старый профиль).

Правило «кого с кем и когда» — blog/services/account_merge.py. Здесь только перенос
записей: все связи модели User переводятся с источника на цель, источник удаляется.
"""
from django.contrib.sessions.models import Session
from django.db import IntegrityError, transaction
from django.utils import timezone

from blog.models import User
from ._base import logger, actor


def clean_telegram_username(value) -> str:
    value = (value or '').strip()
    if 't.me/' in value.casefold():
        value = value[value.casefold().rindex('t.me/') + 5:]
    return value.strip('/').lstrip('@').strip()


def user_history_size(user) -> int:
    """Сколько истории у аккаунта: участия + заявки (кого считать основным при слиянии)."""
    from blog.models import Participation, Application
    return Participation.objects.filter(user=user).count() + Application.objects.filter(user=user).count()


def users_by_telegram_username(username: str, exclude_user_id=None):
    """Аккаунты с таким Telegram-username (без учёта регистра и «@»)."""
    username = clean_telegram_username(username)
    if not username:
        return []
    from django.db.models import Q
    # В базе встречается «@ник» и ссылка t.me/ник (импорт старых баз).
    qs = User.objects.filter(Q(telegram_username__iexact=username) | Q(telegram_username__iexact='@' + username)
                             | Q(telegram_username__iendswith='t.me/' + username))
    if exclude_user_id is not None:
        qs = qs.exclude(pk=exclude_user_id)
    return list(qs)


def _repoint(model, column, source, target):
    """Ссылки `column` source → target; конфликт уникальности — дубль источника удаляется."""
    for row in list(model._base_manager.filter(**{column: source})):
        try:
            with transaction.atomic():
                model._base_manager.filter(pk=row.pk).update(**{column: target})
        except IntegrityError:
            # У цели уже есть такая запись (уникальность) — дубль источника не нужен.
            row.delete()


def _move_relations(source, target):
    """Все ссылки на запись source (обратные FK, M2M с обеих сторон) → target."""
    model = type(source)
    for relation in model._meta.related_objects:
        related, field = relation.related_model, relation.field
        if relation.many_to_many:
            through = getattr(related, field.name).through
            for column in [f for f in through._meta.fields if f.is_relation and f.related_model is model]:
                _repoint(through, column.name, source, target)
        elif relation.one_to_many or relation.one_to_one:
            _repoint(related, field.name, source, target)
    for field in model._meta.many_to_many:  # прямые M2M самой модели (Application.selected_shifts)
        through = field.remote_field.through
        column = next(f for f in through._meta.fields if f.is_relation and f.related_model is model)
        _repoint(through, column.name, source, target)


def fold_record(keep, duplicate, operator=None):
    """Дубль-запись (после слияния аккаунтов у человека две одинаковые) сливается в
    оставшуюся: всё, что ссылалось на дубль, переходит к ней; дубль удаляется."""
    _move_relations(duplicate, keep)
    type(duplicate)._base_manager.filter(pk=duplicate.pk).delete()
    logger.info('MERGE %s: duplicate=%s → %s by=%s', keep._meta.db_table, duplicate.pk, keep.pk,
                actor(operator) if operator else 'system')
    return keep


def merge_user_into(source, target, values: dict, operator=None):
    """Перенести связи source → target, записать в target поля `values`, удалить source."""
    source_id = source.pk
    # Сессии ОБОИХ аккаунтов: после слияния все они должны вести на цель с новой подписью
    # (если перенесён пароль, старая подпись цели стала бы недействительной — вылет).
    ids = {str(source_id), str(target.pk)}
    sessions = [s for s in Session.objects.filter(expire_date__gte=timezone.now())
                if s.get_decoded().get('_auth_user_id') in ids]
    login = values.pop('login', None)
    if login:
        User.objects.filter(pk=source_id).update(login=None)  # освободить уникальный логин
    if 'telegram_id' in values:
        # Освободить уникальный telegram_id источника до записи его в цель.
        User.objects.filter(pk=source_id).update(telegram_id=f'merged:{source_id}')
    _move_relations(source, target)
    for key, value in values.items():
        setattr(target, key, value)
    if login:
        target.login = login
    target.save()
    User.objects.filter(pk=source_id).delete()
    # Веб-сессия продолжается под целью: хеш сессии зависит от пароля, а он перенесён.
    for session in sessions:
        data = session.get_decoded()
        data['_auth_user_id'] = str(target.pk)
        data['_auth_user_hash'] = target.get_session_auth_hash()
        Session.objects.filter(pk=session.pk).update(session_data=Session.objects.encode(data))
    logger.info('MERGE users: source=%s → %s fields=%s by=%s', source_id, actor(target),
                sorted(values) + (['login'] if login else []), actor(operator) if operator else 'user=self')
    return target
