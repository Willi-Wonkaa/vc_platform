"""Статус явки участия — одно правило для таблицы на сайте и переклички в боте.

- «Присутствовал» → часы = длительность смены (целые), full_shift=True;
- «Отсутствовал» (обе причины) → hours=0, full_shift=False;
- ручная корректировка часов (hours_overridden) сбрасывается: явное переключение
  возвращает часы к автоматическим;
- неявка без предупреждения → churn (правило 9), приход → затухание churn.
"""
from django.core.exceptions import PermissionDenied, ValidationError

from blog.logging_utils import get_web_logger
from blog.models import Participation
from blog.services.roles import can_process_applications
from blog.services.stats import recalc_user_aggregates

logger = get_web_logger(__name__)


def set_participation_status(operator, participation, new_status, *, check_access=True, source='веб'):
    """Поставить статус явки. ACL — менеджер или ТЛ позиции (check_access=False — когда
    право уже проверил вызывающий сервис, например подтверждение штабом)."""
    event = participation.event_day.event
    if check_access and not can_process_applications(operator, event.id):
        raise PermissionDenied('Нет доступа к явке этого мероприятия.')
    if event.event_status == 'finished':
        raise ValidationError('Мероприятие завершено — явку менять больше нельзя.')
    if new_status not in dict(Participation.STATUS_CHOICES):
        raise ValidationError('Некорректный статус.')

    old_status = participation.status
    participation.status = new_status
    if new_status == 'attended':
        day = participation.event_day
        participation.hours = max(0, round((day.end_time - day.start_time).total_seconds() / 3600))
        participation.full_shift = True
    else:
        participation.hours = 0
        participation.full_shift = False
    participation.hours_overridden = False
    participation.save(update_fields=['status', 'hours', 'full_shift', 'hours_overridden'])
    recalc_user_aggregates(participation.user)

    if new_status == 'absent_unexcused' and old_status != 'absent_unexcused':
        from blog.services.stats import apply_churn_no_show
        apply_churn_no_show(participation.user, event=event, actor=operator)
    elif new_status == 'attended' and old_status != 'attended':
        from blog.services.stats import apply_churn_activity_decay
        apply_churn_activity_decay(participation.user, event=event)

    logger.info('Явка проставлена (%s): participation=%s event=%s %s→%s by=%s subject=%s',
                source, participation.id, event.id, old_status, new_status,
                getattr(operator, 'pk', None), participation.user_id)
    return participation
