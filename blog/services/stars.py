"""«Крутышка» — звезда «рекомендую» от тим-лидера за конкретную смену (решение 2026-11-14).

Ставит/снимает ТЛ позиции или менеджер (на сайте — строка таблицы набора, в боте —
перекличка). Одна звезда на волонтёра за смену; вместе с ней — запись в комментариях к
волонтёру (source='star'), в заявках видно только число звёзд.
"""
from django.core.exceptions import PermissionDenied
from django.db.models import Count

from data_base import data_controller as dc
from blog.services.roles import can_process_applications


def toggle_star(operator, participation):
    """Поставить или снять звезду. True — теперь стоит."""
    shift = participation.event_day
    if not can_process_applications(operator, shift.event_id):
        raise PermissionDenied('Отмечать «крутышек» может тим-лидер позиции или менеджер.')
    star = dc.volunteer_stars_qs().filter(user_id=participation.user_id, shift=shift).first()
    if star:
        dc.delete_volunteer_star(star, operator)
        return False
    from blog.services.position_pool import position_full_title
    text = f'⭐ Крутышка, рекомендую — смена {shift.day:%d.%m.%Y}, {position_full_title(shift.event)}'
    dc.create_volunteer_star(participation.user, shift, operator, text)
    return True


def has_star(user_id, shift_id):
    return dc.volunteer_stars_qs().filter(user_id=user_id, shift_id=shift_id).exists()


def star_counts(user_ids):
    """{user_id: число звёзд за всё время}."""
    rows = dc.volunteer_stars_qs().filter(user_id__in=list(user_ids)).values('user_id').annotate(n=Count('id'))
    return {r['user_id']: r['n'] for r in rows}
