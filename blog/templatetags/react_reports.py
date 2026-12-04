"""Поля агрегатов и действия менеджерских отчётов."""

from urllib.parse import urlencode

from django.urls import reverse

from blog.services.formatting import fmt_num


def _width(value, total) -> int:
    return round(value / total * 100) if total else 0


def dashboard(context) -> dict:
    """Готовые серверные KPI, ряды для графиков и ссылки экспорта."""
    query = '?' + context['scope_qs']
    payload = {
        'xlsx': reverse('report_period_export') + query,
        'docx': reverse('report_period_pdf', args=['internal']) + query,
        'hasEvents': bool(context['event_count']),
    }
    if not payload['hasEvents']:
        return payload

    report = context['report']
    attendance = report['attendance']
    ratings = report['ratings']
    people = report['top_volunteers']
    max_hours = people[0]['hours'] if people else 0
    payload.update({
        'tiles': [
            {'label': 'Часов волонтёрства', 'value': fmt_num(report['total_hours'])},
            {'label': 'Мероприятий', 'value': report['total_events']}, {'label': 'Смен', 'value': report['total_shifts']},
            {'label': 'Уник. волонтёров', 'value': report['unique_volunteers']},
            {'label': 'Новых волонтёров', 'value': report['new_volunteers']},
            {'label': 'Заявки (обработано / всего)', 'value': report['applications_processed'], 'total': report['applications_total']},
            {'label': 'Людям помогли', 'value': report['people_helped']},
            {'label': 'Смен на волонтёра', 'value': fmt_num(report['avg_shifts_per_person'])},
            {'label': 'Часов на волонтёра', 'value': fmt_num(report['avg_hours_per_person'])},
            {'label': 'Людям помогли / меро', 'value': fmt_num(report['avg_people_helped'])},
        ],
        'efficiency': [{key: event[key] for key in ('title', 'needed', 'attended', 'pct_closed')}
                       for event in context['efficiency']['events']],
        'attendance': {
            **{key: attendance[key] for key in ('total', 'attended', 'absent_excused', 'absent_unexcused')},
            'attPct': _width(attendance['attended'], attendance['total']), 'excPct': _width(attendance['absent_excused'], attendance['total']),
        },
        'people': [{'name': row['name'], 'hours': fmt_num(row['hours']), 'width': _width(row['hours'], max_hours)} for row in people],
        'ratings': {
            'avg': fmt_num(ratings['avg']), 'count': ratings['count'],
            'buckets': [{'label': fmt_num(row['rating']), 'count': row['count'], 'height': _width(row['count'], ratings['max_count'])}
                        for row in ratings['buckets']],
        },
        'lowRated': [{
            'title': event['title'], 'url': reverse('event_detail', args=[event['id']]),
            'rating': fmt_num(event['avg_rating']), 'count': event['fb_count'],
        } for event in report['problem_zones']['low_rated_events']],
    })
    return payload


def dobro(context) -> dict:
    """Строки Добро.ру по охвату с уже рассчитанной доступностью переключателей."""
    ids = context['unlogged_event_ids']
    return {
        'onlyUnlogged': context['only_unlogged'], 'hasLink': context['has_link'] or '',
        'exportUrl': reverse('report_dobro_export') + '?' + urlencode({'scope': 'events', 'event_ids': ','.join(map(str, ids))})
        if ids else '',
        'rows': [{
            'id': row['event'].pk, 'href': reverse('event_detail', args=[row['event'].pk]),
            'title': row['title'], 'url': row['url'], 'kind': row['kind'], 'kindLabel': row['kind_display'],
            'tracksHours': row['tracks_hours'], 'logged': row['logged'], 'finished': row['event'].event_status == 'finished',
            'editUrl': reverse('report_dobro_set_link', args=[row['event'].pk]) if row['kind'] != 'shared' else '',
            'toggleUrl': reverse('report_dobro_toggle', args=[row['event'].pk]) if row['toggle_enabled'] else '',
        } for row in context['rows']],
    }


def _column(field, label, *, sort='', css='', filterable=False, mobile='', column_name='', link=False,
            sort_field='', decimal=False, fallback=None, sort_default=None) -> dict:
    return {
        'field': field, 'label': label, 'columnName': column_name or label, 'mobileLabel': mobile or label,
        'css': css, 'sort': sort, 'sortField': sort_field, 'filterable': filterable, 'link': link,
        'decimal': decimal, 'fallback': fallback, 'sortDefault': sort_default,
    }


def _numeric(field, label, sort, *, decimal=False, **options) -> dict:
    return _column(field, label, sort=sort, css='num mono', decimal=decimal, **options)


_CONTACT_COLUMNS = (
    _column('name', 'ФИО', sort='name', filterable=True, link=True),
    _column('phone', 'Телефон', css='mono', fallback='—'), _column('telegram', 'Telegram', fallback='—'),
)

_VOLUNTEER_COLUMNS = (
    *_CONTACT_COLUMNS,
    _numeric('hours_total', 'Часы (охват)', 'h', decimal=True), _numeric('hours_season', 'Часы за сезон', 'hs', decimal=True),
    _numeric('hours_total', 'Часы за всё время', 'ht', decimal=True), _numeric('events_season', 'Меро за сезон', 'es'),
    _numeric('events_attended', 'Меро за всё время', 'et'), _numeric('avg_hours_per_event', 'Ср. часов на меро', 'avh', decimal=True),
    _numeric('shifts_total', 'Смен всего', 'sh'), _numeric('shifts_season', 'Смен за сезон', 'shs'),
    _numeric('avg_shift_hours', 'Ср. длит. смены, ч', 'avd', decimal=True, mobile='Ср. длит. смены', column_name='Ср. длит. смены'),
    _column('first_event', 'Первое меро', css='mono'), _numeric('days_with_us', 'Дней с нами', 'dwu', fallback='—', sort_default=-1),
    _column('last_event', 'Последнее меро', css='mono'), _column('last_application', 'Последняя заявка', css='mono'),
    _numeric('days_since_last_event', 'Дней с посл. меро', 'dsl', column_name='Дней с последнего меро', fallback='—', sort_default=-1),
    _numeric('churn', 'Churn', 'ch', decimal=True, filterable=True),
)

_APPLICATION_COLUMNS = (
    _numeric('id', 'ID', 'id'), *_CONTACT_COLUMNS,
    _column('event', 'Мероприятие', sort='event', filterable=True, link=True),
    _column('functions', 'Функция'), _column('role', 'Роль'), _column('status', 'Статус', sort='status', filterable=True),
    _column('source', 'Источник', filterable=True), _column('submitted_at', 'Когда подал', css='mono'),
    _column('assigned_by', 'Кто обработал', filterable=True), _column('assigned_at', 'Когда обработано', css='mono'),
    _numeric('wait_hours', 'Ожидание, ч', 'wait', decimal=True, sort_default=-1),
)


def _event_columns(shift_columns) -> tuple:
    return (
        _column('title', 'Название', sort='title', filterable=True, link=True),
        _column('status_display', 'Статус', sort='status', sort_field='status', filterable=True),
        _numeric('shifts_count', 'Смен', 'sh'),
        *(_column(f'shift_{number}', f'Смена {number}', css='mono nowrap') for number in shift_columns),
        _numeric('needed', 'Нужно человек', 'need'), _numeric('submitted', 'Заявок', 'sub'),
        _numeric('approved', 'Принято', 'apr'), _numeric('rejected', 'Отклонено', 'rej'), _numeric('remaining', 'Осталось', 'rem'),
        _column('organization', 'Организация', filterable=True), _column('organizer', 'Организатор'),
        _column('organizer_tg', 'TG организатора'), _column('organizer_phone', 'Телефон организатора', css='mono'),
    )


def _staff_columns(leader: bool) -> tuple:
    return (
        *_CONTACT_COLUMNS,
        _numeric('role_events_season', 'Меро ТЛ за сезон' if leader else 'Меро менеджером за сезон', 'res', mobile='Меро в роли за сезон'),
        _numeric('role_events_total', 'Меро ТЛ всего' if leader else 'Меро менеджером всего', 'ret', mobile='Меро в роли всего'),
        _column('role_assigned_at', 'Назначен ТЛ' if leader else 'Назначен менеджером', css='mono', mobile='Назначен'),
        _numeric('role_days_since_assigned', 'Дней в роли', 'dsa', fallback='—', sort_default=-1),
        _column('role_first_event', 'Первое меро в роли', css='mono'), _column('role_last_event', 'Последнее меро в роли', css='mono'),
        _numeric('role_days_since_first', 'Дней с первого меро', 'dsf', fallback='—', sort_default=-1),
        _numeric('role_days_since_last', 'Дней с последнего меро', 'dsl', fallback='—', sort_default=-1),
        _numeric('role_people_total', 'Людей на его меро (сумма)', 'pt', mobile='Людей (сумма)'),
        _numeric('role_people_avg', 'Людей на меро (среднее)', 'pa', decimal=True, mobile='Людей (среднее)'),
        _numeric('role_apps_processed', 'Заявок обработано', 'ap'),
        _numeric('role_apps_approved', 'Из них принято', 'aa', mobile='Принято'),
        _numeric('role_apps_rejected', 'Из них отклонено', 'ar', mobile='Отклонено'),
        _numeric('hours_total', 'Часы волонтёром (всё)', 'vht', decimal=True, fallback=0),
        _numeric('hours_season', 'Часы волонтёром (сезон)', 'vhs', decimal=True, fallback=0),
        _numeric('events_attended', 'Меро волонтёром (всё)', 'vet', fallback=0),
        _numeric('shifts_total', 'Смен волонтёром', 'vsh', fallback=0),
        _numeric('churn', 'Churn', 'vch', decimal=True, fallback=0, filterable=True),
    )


def _table_spec(active, context):
    if active == 'volunteers':
        return 'rt-volunteers', 'В охвате нет пришедших волонтёров.', _VOLUNTEER_COLUMNS
    if active == 'events':
        return 'rt-events', 'В охвате нет мероприятий.', _event_columns(context['shift_columns'])
    if active == 'applications':
        columns = tuple({**col, 'link': False} if col['field'] == 'name' else col for col in _APPLICATION_COLUMNS)
        return 'rt-apps', 'В охвате нет заявок.', columns
    leader = active == 'teamleaders'
    return 'rt-role', f'В охвате нет {"тим-лидеров" if leader else "менеджеров"}.', _staff_columns(leader)


def _table_href(active, row) -> str:
    if active in ('events', 'applications'):
        return reverse('event_detail', args=[row['id'] if active == 'events' else row['event_id']])
    user_id = row.get('user_id')
    return reverse('profile_detail', args=[user_id]) if user_id else ''


def _table_cell(col, row) -> dict:
    field = col['field']
    value = row.get(field)
    if value is None or value == '':
        value = col['fallback']
    sort = row.get(col['sortField'] or field)
    if sort is None:
        sort = col['sortDefault'] if col['sortDefault'] is not None else value
    return {
        'text': fmt_num(value) if col['decimal'] else value,
        'sort': sort if col['sort'] else None,
        'filter': value if col['filterable'] else None,
    }


def tables(context) -> dict:
    """Белый список ячеек для выбранной таблицы и прежние инструменты фильтрации."""
    active = context['active_table']
    table_id, empty, columns = _table_spec(active, context)
    rows = []
    for source in context['rows']:
        row = source
        if active == 'events':
            row = {**source, **{f'shift_{index}': value for index, value in enumerate(source['shift_cells'], start=1)}}
        rows.append({'href': _table_href(active, row), 'cells': [_table_cell(col, row) for col in columns]})
    return {
        'active': active, 'id': table_id, 'empty': empty, 'hasEvents': bool(context['event_count']),
        'xlsx': reverse('report_period_export') + '?' + context['scope_qs'],
        'tabs': [{key: tab[key] for key in ('key', 'title')} for tab in context['tables']],
        'columns': [{key: col[key] for key in ('label', 'columnName', 'mobileLabel', 'css', 'sort', 'filterable', 'link')}
                    for col in columns], 'rows': rows,
    }
