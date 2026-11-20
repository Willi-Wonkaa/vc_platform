"""Доступ к данным технического бота: подписчики, очередь событий, журнал действий.

Это техническая телеметрия (как analytics.py): вставки частые и дешёвые, поэтому
в vc.db не логируются построчно — только изменения подписчиков."""
from datetime import timedelta

from django.db.models import Count, Max, Min, Q
from django.utils import timezone

from blog.models import BotSessionPing, InteractionLog, OpsEvent, OpsSubscriber, User, WebClientIP
from ._base import logger


# --- подписчики ---------------------------------------------------------------------

def ops_subscribers_qs():
    return OpsSubscriber.objects.all()


def get_ops_subscriber(telegram_id):
    return OpsSubscriber.objects.filter(telegram_id=str(telegram_id)).first()


def ops_subscriber_by_username(username):
    username = (username or '').lstrip('@')
    return OpsSubscriber.objects.filter(username__iexact=username).order_by('telegram_id').first() if username else None


def bind_ops_subscriber(subscriber, telegram_id, username='', full_name=''):
    """Человек из вайт-листа (добавлен по нику) впервые написал — запоминаем его id."""
    subscriber.telegram_id, subscriber.last_seen_at = str(telegram_id), timezone.now()
    subscriber.username, subscriber.full_name = (username or subscriber.username)[:100], full_name[:200]
    subscriber.save(update_fields=['telegram_id', 'username', 'full_name', 'last_seen_at'])
    logger.info('UPDATE ops_subscribers bind: @%s → tg=%s', subscriber.username, telegram_id)
    return subscriber


def allow_ops_username(username, added_by=''):
    username = username.lstrip('@')[:100]
    subscriber = ops_subscriber_by_username(username)
    if subscriber is None:
        subscriber = OpsSubscriber.objects.create(telegram_id=None, username=username, allowed=True, added_by=added_by[:100])
    else:
        subscriber.allowed, subscriber.added_by = True, added_by[:100]
        subscriber.save(update_fields=['allowed', 'added_by'])
    logger.info('UPDATE ops_subscribers allow: @%s by %s', username, added_by)
    return subscriber


def deny_ops_username(username):
    count = OpsSubscriber.objects.filter(username__iexact=username.lstrip('@')).update(allowed=False)
    logger.info('UPDATE ops_subscribers deny: @%s (%s)', username, count)
    return count


def save_ops_subscriber(telegram_id, *, username='', full_name='', allowed=True):
    obj, created = OpsSubscriber.objects.get_or_create(
        telegram_id=str(telegram_id), defaults={'username': username[:100], 'full_name': full_name[:200], 'allowed': allowed})
    obj.username, obj.full_name, obj.last_seen_at = username[:100], full_name[:200], timezone.now()
    obj.save(update_fields=['username', 'full_name', 'last_seen_at'])
    if created:
        logger.info('INSERT ops_subscribers: tg=%s allowed=%s', telegram_id, allowed)
    return obj, created


def set_ops_topic(subscriber, topic, enabled):
    subscriber.topics = {**subscriber.topics, topic: bool(enabled)}
    subscriber.save(update_fields=['topics'])
    logger.info('UPDATE ops_subscribers topics: tg=%s %s=%s', subscriber.telegram_id, topic, enabled)
    return subscriber


# --- события ------------------------------------------------------------------------

def create_ops_event(kind, text, payload=None):
    return OpsEvent.objects.create(kind=kind, text=text[:4000], payload=payload or {})


def pending_ops_events(limit=50, kind=None, exclude_kind=None):
    qs = OpsEvent.objects.filter(sent_at__isnull=True)
    if kind:
        qs = qs.filter(kind=kind)
    if exclude_kind:
        qs = qs.exclude(kind=exclude_kind)
    return list(qs.order_by('pk')[:limit])


def mark_ops_events_sent(ids):
    OpsEvent.objects.filter(pk__in=list(ids)).update(sent_at=timezone.now())


def ops_events_qs():
    return OpsEvent.objects.all()


# --- журнал действий ----------------------------------------------------------------

def create_interaction(source, *, user=None, telegram_id='', username='', action='', detail=None, duration_ms=None):
    return InteractionLog.objects.create(
        source=source, user=user, telegram_id=str(telegram_id or '')[:64], username=(username or '')[:100],
        action=(action or '')[:500], detail=detail or {}, duration_ms=duration_ms)


def interactions_after(last_id, limit=200):
    return list(InteractionLog.objects.filter(pk__gt=last_id).select_related('user').order_by('pk')[:limit])


def last_interaction_id():
    return InteractionLog.objects.order_by('-pk').values_list('pk', flat=True).first() or 0


def user_interactions(user, source, limit=None):
    qs = InteractionLog.objects.filter(user=user, source=source).order_by('-pk')
    return list(qs[:limit] if limit else qs)


def user_presence_facts(user):
    """REQ-UI-002: сырьё для иконок «был на сайте / писал боту» — три агрегирующих запроса на одного
    человека. Сайт: журнал `web` без действий техадмина «под пользователем». Бот: журнал `bot`
    и пинги по пользователю, а журнал — ещё и по цифровому telegram_id (писал до регистрации).
    Возвращает {'web': {first, last}, 'bot_log': {...}, 'bot_ping': {...}}."""
    agg = {'first': Min('created_at'), 'last': Max('created_at')}
    web = (InteractionLog.objects.filter(user=user, source='web')
           .exclude(detail__has_key='impersonated_by').aggregate(**agg))
    bot_filter = Q(user=user)
    tid = str(user.telegram_id or '')
    if tid.isdigit():
        bot_filter |= Q(telegram_id=tid)
    bot_log = InteractionLog.objects.filter(bot_filter, source='bot').aggregate(**agg)
    bot_ping = BotSessionPing.objects.filter(user=user).aggregate(**agg)
    return {'web': web, 'bot_log': bot_log, 'bot_ping': bot_ping}


def load_stats(minutes):
    """Нагрузка за последние `minutes` минут."""
    since = timezone.now() - timedelta(minutes=minutes)
    logs = InteractionLog.objects.filter(created_at__gte=since)
    bot = logs.filter(source='bot').aggregate(
        n=Count('pk'), users=Count('telegram_id', distinct=True))
    web = logs.filter(source='web').aggregate(
        n=Count('pk'), users=Count('user', distinct=True),
        guests=Count('detail__ip', distinct=True, filter=Q(user__isnull=True)))
    slow_web = logs.filter(source='web', duration_ms__gte=3000).count()
    slow_bot = logs.filter(source='bot', duration_ms__gte=3000).count()
    events = dict(OpsEvent.objects.filter(created_at__gte=since).values_list('kind').annotate(n=Count('pk')))
    return {'bot': bot, 'web': web, 'slow_web': slow_web, 'slow_bot': slow_bot, 'events': events}


def find_users(query, limit=10):
    """Пользователь по @нику, telegram_id, телефону, логину, id или ФИО."""
    query = (query or '').strip()
    if not query:
        return []
    nick = query.lstrip('@')
    found = User.objects.filter(Q(telegram_username__iexact=nick) | Q(telegram_id=query) | Q(login__iexact=query))
    if query.isdigit():
        found = found | User.objects.filter(pk=int(query))
    digits = ''.join(ch for ch in query if ch.isdigit())
    if len(digits) >= 10:
        found = found | User.objects.filter(phone__endswith=digits[-10:])
    result = list(found.distinct()[:limit])
    if not result:
        parts = query.split()
        q = Q()
        for part in parts:
            q &= Q(first_name__icontains=part) | Q(last_name__icontains=part)
        result = list(User.objects.filter(q)[:limit]) if parts else []
    return result


def recent_users(limit=20, offset=0):
    """Люди по последнему действию (свежие сверху): [(user, last_at, tg_name)]."""
    from django.db.models import Max
    rows = (InteractionLog.objects.filter(user__isnull=False).values('user').annotate(last=Max('created_at'))
            .order_by('-last')[offset:offset + limit])
    users = {u.pk: u for u in User.objects.filter(pk__in=[r['user'] for r in rows])}
    result = []
    for row in rows:
        user = users.get(row['user'])
        if user is None:
            continue
        tg = (InteractionLog.objects.filter(user=user, source='bot').exclude(detail__tg_name='')
              .order_by('-pk').values_list('detail__tg_name', flat=True).first())
        result.append((user, row['last'], tg or ''))
    return result


def recent_users_count():
    return InteractionLog.objects.filter(user__isnull=False).values('user').distinct().count()


def get_user(pk):
    return User.objects.filter(pk=pk).first()


# --- IP веб-клиентов ----------------------------------------------------------------

def touch_web_ip(ip, user=None, *, user_agent='', path=''):
    """Отметить запрос с IP: (запись, новая ли пара «IP + человек»)."""
    from django.db.models import F
    row = WebClientIP.objects.filter(ip=ip, user=user).first()
    if row is None:
        return WebClientIP.objects.create(ip=ip, user=user, user_agent=user_agent[:400], last_path=path[:500]), True
    WebClientIP.objects.filter(pk=row.pk).update(
        requests=F('requests') + 1, last_seen_at=timezone.now(),
        user_agent=user_agent[:400] or row.user_agent, last_path=path[:500])
    return row, False


def user_web_ips(user, limit=10):
    """IP человека, свежие сверху."""
    return list(WebClientIP.objects.filter(user=user).order_by('-last_seen_at')[:limit])
