"""Пересчёт кэш-агрегатов пользователя и churn (db.md, бизнес-правила 1, 9)."""
import math
from datetime import timedelta

from django.db.models import Sum, Count, Q
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger

logger = get_web_logger(__name__)


def _const(name: str, default: float) -> float:
    return dc.get_const(name, default=default)


def log_churn_change(user, reason, delta, *, actor=None, event=None, note=None, force=False):
    """Записать изменение churn_score в журнал (ChurnLog). Вызывается ВСЕМИ точками,
    где меняется churn: неявка, списание за активность, сброс по сезону, блокировка/
    разблокировка. new_value берём из user.churn_score (уже пересчитанного). delta≈0
    (незначимое списание за активность) не логируем, чтобы не засорять историю — КРОМЕ
    случая `force=True`: событийные записи (блокировка менеджером) должны попасть в
    журнал даже при delta=0, важен сам факт события, а не изменение числа.

    Запись идёт через data_controller (единый слой доступа + аудит), а не прямым ORM."""
    if abs(delta) < 1e-9 and not force:
        return
    dc.create_churn_log(
        user=user, reason=reason, delta=delta, new_value=user.churn_score or 0,
        actor_user=actor, event=event, note=note,
    )


def current_season():
    today = timezone.localdate()
    return (
        dc.seasons_qs().filter(start_season__lte=today)
        .filter(Q(end_season__isnull=True) | Q(end_season__gte=today))
        .order_by('-start_season')
        .first()
    )


def _event_and_shift_counts(qs):
    """(мероприятий, смен) по участиям: мероприятие — EventGroup, позиция без него — сама по себе."""
    keys = set()
    for group_id, event_id in qs.values_list('event_day__event__event_group_id', 'event_day__event_id'):
        keys.add(('g', group_id) if group_id else ('e', event_id))
    return len(keys), qs.count()


def recalc_user_aggregates(user):
    """Пересчитывает часы, мероприятия и смены (всего / за сезон) по participations.status='attended'.

    REQ-STAT-001: мероприятия — уникальные EventGroup, смены — число участий.
    """
    attended = dc.participations_qs().filter(user=user, status='attended')

    user.total_hours = attended.aggregate(hours=Sum('hours'))['hours'] or 0
    user.total_event_count, user.total_shift_count = _event_and_shift_counts(attended)

    season = current_season()
    if season:
        season_qs = attended.filter(
            event_day__day__gte=season.start_season,
        )
        if season.end_season:
            season_qs = season_qs.filter(event_day__day__lte=season.end_season)
        user.season_hours = season_qs.aggregate(hours=Sum('hours'))['hours'] or 0
        user.season_event_count, user.season_shift_count = _event_and_shift_counts(season_qs)
    else:
        user.season_hours = 0
        user.season_event_count = 0
        user.season_shift_count = 0

    last = attended.order_by('-event_day__day').first()
    user.last_event_at = last.created_at if last else user.last_event_at

    user.save(update_fields=[
        'total_hours', 'total_event_count', 'season_hours', 'season_event_count',
        'total_shift_count', 'season_shift_count', 'last_event_at',
    ])

    # Источник большинства достижений — участия/часы; пересчитаны — сразу доначисляем
    # достижения в той же операции (инвариант «тронул источник агрегата — пересчитай»,
    # coding-principles §6). Импорт локальный: избегаем цикла stats↔achievements.
    from blog.services.achievements import recalc_user_achievements
    recalc_user_achievements(user)


def apply_churn_no_show(user, *, event=None, actor=None):
    """+churn_no_show_penalty за неявку без предупреждения (правило 9)."""
    penalty = _const('churn_no_show_penalty', 1)
    before = user.churn_score or 0
    user.churn_score = before + penalty
    hit_blacklist = _apply_blacklist_if_needed(user)
    user.save(update_fields=['churn_score', 'status'])
    log_churn_change(
        user, 'no_show', (user.churn_score or 0) - before,
        actor=actor, event=event,
        note='Достигнут порог — блокировка' if hit_blacklist else None,
    )


def apply_churn_activity_decay(user, *, event=None):
    """Списание за активность: -churn_activity_base / e^(N меро за последний месяц + 1)."""
    base = _const('churn_activity_base', 3)
    window_days = _const('churn_activity_window_days', 30)
    month_ago = timezone.now() - timedelta(days=window_days)
    n = dc.participations_qs().filter(
        user=user, status='attended', created_at__gte=month_ago
    ).count()
    decay = base / math.exp(n + 1)
    before = user.churn_score or 0
    user.churn_score = max(0.0, before - decay)
    user.save(update_fields=['churn_score'])
    log_churn_change(user, 'activity_decay', (user.churn_score or 0) - before, event=event)


def _apply_blacklist_if_needed(user):
    """Возвращает True, если пользователь был отправлен в блэклист этим вызовом."""
    threshold = _const('churn_blacklist_threshold', 5)
    if (user.churn_score or 0) >= threshold and user.status != 'blacklisted':
        user.status = 'blacklisted'
        logger.warning(
            'Волонтёр отправлен в блэклист по churn: user=%s churn_score=%.2f threshold=%.2f',
            user.id, user.churn_score or 0, threshold,
        )
        return True
    return False


def is_pgas_star(user) -> bool:
    threshold = _const('pgas_hours_threshold', 100)
    return (user.season_hours or 0) >= threshold


def recruit_status_for_shift(shift):
    """closed, когда approved >= recruit_close_ratio * volunteer_needed смены (правило 10).

    Заявка сейчас подаётся на мероприятие целиком (выбор конкретных смен ещё не
    реализован — см. ApplicationForm), поэтому одобренные заявки считаются общими
    по всему мероприятию и сравниваются с потребностью именно этой смены."""
    ratio = _const('recruit_close_ratio', 1.2)
    needed = shift.volunteer_needed or 0
    approved = dc.applications_qs().filter(event=shift.event, status='approved').count()
    if needed and approved >= ratio * needed:
        return 'closed'
    return 'open'


def close_season(season):
    """Закрытие сезона (правила 9/11): снимок ненулевого churn в churn_history,
    carryover, обнуление season_*; если следующий не задан — создаётся следующий
    календарный год (сезон = 1 января — 31 декабря). Возвращает созданный сезон или None."""
    min_seasons = _const('churn_carryover_min_seasons', 2)
    for user in dc.users_qs().filter(churn_score__gt=0):
        dc.create_churn_history(user=user, season=season, churn_score=user.churn_score)
        before = user.churn_score
        past_seasons = dc.churn_history_qs().filter(user=user).count()
        if past_seasons >= min_seasons:
            user.churn_score = user.churn_score / 2
        else:
            user.churn_score = 0
        user.save(update_fields=['churn_score'])
        log_churn_change(
            user, 'season_reset', (user.churn_score or 0) - before,
            note=f'Завершение сезона «{season}»',
        )

    dc.reset_all_season_counters()

    today = timezone.localdate()
    if not season.end_season or season.end_season > today:
        season.end_season = today
        season.save(update_fields=['end_season'])

    next_start = season.end_season + timedelta(days=1)
    has_next = dc.seasons_qs().filter(start_season__gte=next_start).exists()
    logger.info('Сезон закрыт: season=%s end=%s создан_следующий=%s', season.id, season.end_season, not has_next)
    if not has_next:
        return dc.create_season(next_start, next_start.replace(month=12, day=31))
    return None


def ensure_calendar_season():
    """Сезон = календарный год. Зовётся раз в минуту циклом бота (tg_bot/notifier.py).

    Есть сезон на сегодня — ничего не делаем. Иначе прошлый сезон закрывается
    обычным close_season (снимок churn, обнуление сезонных счётчиков) и открывается
    следующий год; сезонов нет вовсе — создаётся текущий год. Возвращает текущий сезон."""
    today = timezone.localdate()
    season = current_season()
    if season:
        return season
    last = dc.seasons_qs().filter(start_season__lte=today).order_by('-start_season').first()
    if last is not None:
        close_season(last)
        season = current_season()
        if season:
            logger.info('Новый сезон по календарю: %s', season)
            return season
    start, end = today.replace(month=1, day=1), today.replace(month=12, day=31)
    if dc.seasons_qs().filter(start_season__lte=end, end_season__gte=start).exists():
        start = today  # не перекрываем вручную заведённый кусок года
    season = dc.create_season(start, end)
    logger.info('Создан сезон по календарю: %s', season)
    return season
