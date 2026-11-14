"""Сезон = календарный год (решение 2026-11-14): текущий сезон → 1 января — 31 декабря,
сезонные счётчики пользователей пересчитываются под новые границы.

Прошлых сезонов нет (решение пользователя), поэтому меняется только сезон на сегодня.
"""
import datetime

from django.db import migrations
from django.db.models import Count, Sum
from django.utils import timezone


def forwards(apps, schema_editor):
    Season = apps.get_model('blog', 'Season')
    User = apps.get_model('blog', 'User')
    Participation = apps.get_model('blog', 'Participation')
    today = timezone.localdate()
    start, end = datetime.date(today.year, 1, 1), datetime.date(today.year, 12, 31)
    current = (Season.objects.filter(start_season__lte=today)
               .exclude(end_season__lt=today).order_by('-start_season').first())
    if current:
        Season.objects.filter(pk=current.pk).update(start_season=start, end_season=end)
    else:
        Season.objects.create(start_season=start, end_season=end)

    totals = {
        row['user_id']: row for row in Participation.objects.filter(
            status='attended', event_day__day__gte=start, event_day__day__lte=end,
        ).values('user_id').annotate(hours=Sum('hours'), count=Count('id'))
    }
    for user in User.objects.only('id', 'season_hours', 'season_event_count'):
        row = totals.get(user.pk)
        hours, count = (row['hours'] or 0, row['count']) if row else (0, 0)
        if (user.season_hours, user.season_event_count) != (hours, count):
            User.objects.filter(pk=user.pk).update(season_hours=hours, season_event_count=count)


class Migration(migrations.Migration):
    dependencies = [('blog', '0074_auth_token_reusable')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
