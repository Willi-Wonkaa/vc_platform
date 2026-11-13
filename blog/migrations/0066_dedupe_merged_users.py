"""Разово: схлопнуть дубли, оставшиеся после слияний аккаунтов до 2026-11-13.

Слияние переносило записи второго аккаунта как есть: если оба были тим-лидерами одной
функции (или в одной смене / заявке на одну позицию), у оставшегося — две записи.
Сейчас слияние схлопывает их само (`account_merge.dedupe_user_records`); здесь — то же
для уже слитых. На пустой базе дублей нет — код сервиса не вызывается.
"""
from django.db import migrations
from django.db.models import Count


def _duplicated_users(apps):
    ids = set()
    checks = [
        ('EventStaff', ('user', 'event', 'staff_role'), {}),
        ('Participation', ('user', 'event_day'), {}),
        ('Application', ('user', 'event'), {'user__isnull': False, 'status__in': ['new', 'approved', 'rejected']}),
        ('TeamLeader', ('user',), {'revoked_at__isnull': True}),
        ('Manager', ('user',), {'revoked_at__isnull': True}),
    ]
    for model_name, fields, filters in checks:
        model = apps.get_model('blog', model_name)
        rows = model.objects.filter(**filters).values(*fields).annotate(n=Count('pk')).filter(n__gt=1)
        ids.update(row['user'] for row in rows)
    return ids


def dedupe(apps, schema_editor):
    if schema_editor.connection.alias != 'default':
        return  # отдельная БД архива аккаунтов — не наше
    ids = _duplicated_users(apps)
    if not ids:
        return
    from blog.models import User
    from blog.services.account_merge import dedupe_user_records
    from blog.services.stats import recalc_user_aggregates
    for user in User.objects.filter(pk__in=ids):
        dedupe_user_records(user)
        recalc_user_aggregates(user)


class Migration(migrations.Migration):
    dependencies = [('blog', '0065_eventgroup_letter')]
    operations = [migrations.RunPython(dedupe, migrations.RunPython.noop)]
