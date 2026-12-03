"""Read model for the user table, including a revision for private browser caching."""
import hashlib
import json
import re

from django.core.paginator import Paginator
from django.db.models import OuterRef, Subquery, Q
from django.utils import timezone

from data_base import data_controller as dc
from blog.services.requirements import _age_on


SEARCH_FIELDS = ('first_name', 'last_name', 'middle_name', 'telegram_username')


def normalize_query(query):
    return ' '.join(str(query or '').split())[:255]


def _phone_pattern(digits):
    """Цифры номера в любом оформлении (+7 (900) 123-45-67): между цифрами — что угодно."""
    if len(digits) == 11 and digits[0] in '78':
        digits = digits[1:]
    return r'\D*'.join(digits)


def search_users(users, query):
    """Единый серверный поиск людей (список пользователей, выбор людей в формах):
    все слова в любом порядке по ФИО и Telegram, без регистра, ё/е, без @; цифры —
    по телефону (запрос целиком из цифр/+-() — один номер: «8 900 123-67-67», «6767»).

    SQLite LOWER/LIKE does not fold Cyrillic. Django's SQLite REGEXP uses Python's
    Unicode-aware re; PostgreSQL supports the same escaped, case-insensitive pattern."""
    query = normalize_query(query)
    if query and re.fullmatch(r'[\d\s+()\-]+', query) and len(re.sub(r'\D', '', query)) >= 3:
        return users.filter(phone__iregex=_phone_pattern(re.sub(r'\D', '', query)))
    for token in query.casefold().replace('ё', 'е').replace('@', '').split():
        pattern = ''.join('[её]' if char == 'е' else re.escape(char) for char in token)
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{field + '__iregex': pattern})
        if token.isdigit() and len(token) >= 3:
            condition |= Q(phone__iregex=_phone_pattern(token))
        users = users.filter(condition)
    return users


def picker_label(user):
    """Подпись в выборе людей: «Киркоров И. 67-67, kl-kl» — фамилия, инициал, последние
    4 цифры телефона, первые и последние 2 символа Telegram (различать тёзок, не
    раскрывая контакты целиком). Принимает пользователя или dict из .values()."""
    get = (lambda k: user.get(k)) if isinstance(user, dict) else (lambda k: getattr(user, k, None))
    last, first = (get('last_name') or '').strip(), (get('first_name') or '').strip()
    name = ' '.join(part for part in (last, f'{first[0]}.' if first else '') if part) or f"#{get('id')}"
    extra = []
    digits = re.sub(r'\D', '', get('phone') or '')
    if len(digits) >= 4:
        extra.append(f'{digits[-4:-2]}-{digits[-2:]}')
    tg = (get('telegram_username') or '').strip().lstrip('@')
    if tg:
        extra.append(f'{tg[:2]}-{tg[-2:]}' if len(tg) >= 4 else tg)
    return f"{name} {', '.join(extra)}".strip() if extra else name


def user_table_context(*, full=False, page_number=None, owner_id, query='', role=''):
    query = normalize_query(query)
    role = role if role in ('manager', 'team_lead', 'volunteer') else ''
    manager_ids = set(dc.managers_qs().filter(revoked_at__isnull=True).values_list('user_id', flat=True))
    team_leader_ids = set(dc.team_leaders_qs().filter(revoked_at__isnull=True).values_list('user_id', flat=True))
    temp_ids = set(dc.event_staff_qs().filter(staff_role='team_lead').exclude(event__event_status='finished')
                   .values_list('user_id', flat=True)) - team_leader_ids - manager_ids
    last_event = (
        dc.participations_qs().filter(user=OuterRef('pk'), status='attended', hours__gt=0)
        .order_by('-event_day__day').values('event_day__day')[:1]
    )
    # Only table columns: no passwords, questionnaire, contacts or QR tokens in this read.
    users = dc.users_qs().only(
        'id', 'first_name', 'last_name', 'middle_name', 'telegram_username', 'telegram_id',
        'birthday', 'status', 'season_hours', 'total_hours', 'preferred_contact_methods',
        'season_event_count', 'total_event_count', 'season_shift_count', 'total_shift_count',
    ).annotate(last_attended_day=Subquery(last_event)).order_by('-created_at', '-pk')
    users = search_users(users, query)
    if role == 'manager':
        users = users.filter(pk__in=manager_ids)
    elif role == 'team_lead':
        users = users.filter(pk__in=team_leader_ids - manager_ids)
    elif role == 'volunteer':
        users = users.exclude(pk__in=manager_ids | team_leader_ids)
    if full:
        users = list(users)
    paginator = Paginator(users, max(len(users), 1) if full else 40)
    page = paginator.get_page(1 if full else page_number)
    today = timezone.localdate()
    revision = []
    for user in page:
        user.table_age = _age_on(user.birthday, today) if user.birthday and user.birthday <= today else None
        user.table_role = ('manager' if user.pk in manager_ids else
                           'team_lead' if user.pk in team_leader_ids else
                           'temp_team_lead' if user.pk in temp_ids else 'volunteer')  # REQ-ROLE-001
        if full:
            revision.append([
                user.pk, user.first_name, user.last_name, user.middle_name,
                user.telegram_username, user.telegram_id, user.status, user.table_age,
                user.table_role, user.last_attended_day, user.season_hours, user.total_hours,
                user.season_event_count, user.total_event_count, user.preferred_contact_methods,
                user.season_shift_count, user.total_shift_count,
            ])
    # Version changes whenever the row markup changes. Local day also refreshes ages.
    digest = hashlib.sha256(json.dumps(
        ['user-table-v7', owner_id, today, query, role, revision], default=str, ensure_ascii=False,
    ).encode()).hexdigest() if full else None
    return {'page_obj': page, 'manager_ids': manager_ids, 'team_leader_ids': team_leader_ids,
            'table_etag': '"' + digest + '"' if digest else None,
            'search_query': query, 'search_role': role}
