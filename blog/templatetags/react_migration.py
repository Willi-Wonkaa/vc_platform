"""Данные экранов старого импорта. Сами операции остаются в сервисах миграции."""

from django.middleware.csrf import get_token
from django.template.defaultfilters import truncatechars
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.services.formatting import fmt_time


def _document(document):
    return {
        'id': document.pk, 'title': document.title or document.file_name, 'filename': document.file_name,
        'version': document.version, 'date': date(document.uploaded_at, 'd.m.Y'),
        'applied': bool(document.applied_at), 'warnings': list(document.warnings or ()),
    }


def _group(group):
    return {'id': group.pk, 'title': group.title, 'url': reverse('legacy_migration_group', args=[group.pk])}


def _state(state):
    return {name: state[name] for name in ('code', 'tone', 'label', 'hint')}


def _progress(item):
    return {
        'total': item['total'], 'loaded': item['loaded'], 'pending': [
            {'id': row['column'].pk, 'name': row['column'].header_line,
             'state': _state(row['state'])} for row in item['pending']
        ],
    }


def hub(context) -> dict:
    return {
        'settingsUrl': reverse('settings'),
        'bases': [{
            **_progress(item), 'id': item['base'].pk, 'year': item['base'].year,
            'url': reverse('legacy_migration_base', args=[item['base'].pk]),
            'filename': item['base'].file_name, 'date': date(item['base'].uploaded_at, 'd.m.Y H:i'),
            'peopleLoaded': bool(item['base'].people_loaded_at),
        } for item in context['bases']],
        'groups': [{**_group(item['group']), **_progress(item),
                    'documents': [_document(document) for document in item['documents']]} for item in context['groups']],
        'library': [{
            **_document(item['document']), 'group': _group(item['group']) if item['group'] else None,
            'groupDeleted': item['group_deleted'], 'dates': [date(day, 'd.m.Y') for day in item['dates']],
            'positions': item['positions'], 'warnings': list(item['warnings']),
        } for item in context['library']],
    }


def job(context) -> dict:
    item = context['item']
    return {
        'url': reverse('legacy_migration_job', args=[item['job'].pk]), 'reload': bool(context.get('reload')),
        'csrfToken': get_token(context['request']), 'next': context['request'].get_full_path(),
        'state': {key: item['status'][key] for key in ('status', 'label', 'percent', 'message')},
    }


def _finished_job(context):
    item = context.get('last_job')
    if item and item['status']['status'] != 'running':
        return job({'item': item, 'request': context['request']})
    return None


def _column(item):
    column = item['column']
    return {
        'id': column.pk, 'header': column.header, 'shortTitle': truncatechars(column.header, 40),
        'year': column.base.year, 'day': date(column.day, 'd.m.Y'), 'isoDay': date(column.day, 'Y-m-d'),
        'fap': column.fap_document.title if column.fap_document else '',
        'lockedDay': bool(column.fap_document_id or column.loaded_at), 'loaded': bool(column.loaded_at),
        'skipped': column.skipped, 'people': item['people'], 'state': _state(item['state']),
    }


def _base_column(item):
    return {
        **_column(item), 'group': _group(item['group']) if item['group'] else None,
        'selected': item['fap_selected'], 'suggested': item['fap_suggested'],
        'choices': [{'label': choice['label'], 'days': [
            {'value': day['value'], 'label': f"{choice['document'].title} · {date(day['day'], 'd.m.Y (D)')}"}
            for day in choice['days']
        ]} for choice in item['fap_options']],
    }


def base(context) -> dict:
    base = context['base']
    free = context['free_columns']
    return {
        'backUrl': reverse('legacy_migration'), 'year': base.year, 'filename': base.file_name,
        'uploaded': date(base.uploaded_at, 'd.m.Y H:i'), 'peopleLoaded': date(base.people_loaded_at, 'd.m.Y H:i'),
        'people': context['people_count'], 'job': _finished_job(context),
        'columns': [_base_column(item) for item in context['columns']],
        'free': [{'id': item['column'].pk, 'name': item['column'].header} for item in free],
        'titleHint': free[0]['column'].title_hint if free else '',
        'groups': [{'id': group.pk, 'title': group.title} for group in context['all_groups']],
    }


def _profile(user):
    return {'id': user.pk, 'name': user.full_name, 'url': reverse('profile_detail', args=[user.pk])}


def _preview(preview):
    if not preview:
        return None
    return {
        'document': _document(preview['document']), 'applied': preview['applied'],
        'functions': [{
            'name': function['name'], 'url': reverse('event_detail', args=[function['event'].pk]) if function['event'] else '',
            'leaders': [{
                'name': leader['name'], 'days': leader['days'],
                'profile': _profile(leader['user']) if leader['user'] else None,
            } for leader in function['leaders']],
            'days': [{
                'day': date(day['day'], 'd.m.Y'), 'shift': f"{fmt_time(day['start'])}–{fmt_time(day['end'])}",
                'needed': day['needed'], 'positions': day['positions'], 'people': day['people'],
            } for day in function['days']],
        } for function in preview['functions']],
    }


def group(context) -> dict:
    group = context['group']
    return {
        **_group(group), 'backUrl': reverse('legacy_migration'), 'eventUrl': reverse('event_group_detail', args=[group.pk]),
        'columns': [{**_column(item), 'missing': list(item['state'].get('missing') or ())} for item in context['columns']],
        'ready': list(context['ready_ids']), 'unmapped': context['unmapped'], 'job': _finished_job(context),
        'documents': [_document(document) for document in context['documents']],
        'overlaps': [{
            'profile': _profile(item['user']),
            'shifts': [f"{shift.event.title} · {date(shift.day, 'd.m')} {fmt_time(shift.start_time)}–{fmt_time(shift.end_time)}"
                       for shift in item['shifts']],
        } for item in context['overlaps']],
        'positions': [{'id': item.pk, 'name': item.function_label} for item in context['positions']],
        'functions': [{'id': item.pk, 'name': item.name} for item in context['other_functions']],
        'rows': [{
            'key': row['key'], 'raw': row['raw'], 'selected': str(row['selected'] or ''),
            'mapped': bool(row['mapping']), 'suggested': bool(row['suggestion'] and row['suggestion'].get('position')),
            'teamLead': row['is_team_lead'],
            'counts': [{'id': column.pk, 'day': date(column.day, 'd.m') or 'без даты', 'count': count}
                       for column, count in row['counts']],
        } for row in context['rows']],
        'preview': _preview(context.get('preview')),
    }
