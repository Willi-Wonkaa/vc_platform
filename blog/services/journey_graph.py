"""REQ-STAT-002 / REQ-STAT-003: граф пользовательских путей (теханалитика), версия 2.

Источник — `InteractionLog` (сырые логи не меняются). Инкрементально (курсор) превращаем
действия в шаги человека `journey_steps` (с ролью на момент обработки). Граф и «путь человека»
считаются на лету из шагов за период под порог разрыва сессии, выбранный в интерфейсе:
пауза больше порога — новая сессия со своими виртуальными узлами «Вход» и «Выход».

Объём: не больше `MAX_STEPS` последних шагов периода (иначе `truncated`); результат кэшируется
на `CACHE_TTL` по фильтрам, порогу и курсору обработки (новые логи → другой ключ).

Ограничения: роль — на момент обработки лога (прошлые роли не восстанавливаются); гость сайта
отслеживается по ключу сессии (не по IP), бот без профиля — по telegram_id; один человек с
разными идентичностями (гость → вошёл) в одну цепочку не склеивается.
"""
import datetime
import hashlib

from django.core.cache import cache
from django.urls import Resolver404, resolve
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger
from blog.services import roles

logger = get_web_logger(__name__)

SESSION_GAP_CONST = 'journey_session_gap_min'
SESSION_GAP_DEFAULT = 30
GAP_CHOICES = [(15, '15 мин'), (30, '30 мин'), (60, '1 час'), (180, '3 часа'), (1440, '1 день')]
GAP_MAX = 30 * 24 * 60
BATCH = 5000
MAX_STEPS = 200000
TOP_EDGES = 80
PERSON_LIMIT = 500
CACHE_TTL = 600
ENTRY_ID, EXIT_ID = '__entry__', '__exit__'
ROLES = [('guest', 'Гость'), ('volunteer', 'Волонтёр'), ('temp_team_lead', 'Временный тимлид'),
         ('team_leader', 'Тимлид'), ('hq', 'Штаб'), ('manager', 'Менеджер'), ('tech_admin', 'Техадмин')]
SOURCES = [('bot', 'Telegram-бот'), ('web', 'Сайт')]


# --- Логи → шаги -------------------------------------------------------------------------------

def normalize_step(log):
    """(source, step) или None, если событие не шаг (POST, ajax, редиректы, ошибки)."""
    d = log.detail or {}
    if log.source == 'web':
        if d.get('method') != 'GET' or d.get('ajax') or (d.get('status') or 200) != 200:
            return None
        name = d.get('view') or ''
        if not name:
            try:
                name = resolve(d.get('path') or '').view_name
            except Resolver404:
                return None
        return ('web', name[:200]) if name else None
    if d.get('kind') == 'callback':
        label = (d.get('button') or '').strip() or (d.get('data') or '').split(':')[0]
        return ('bot', ('кнопка: ' + label)[:200]) if label else None
    text = (d.get('data') or '').strip()
    if text.startswith('/'):
        return ('bot', text.split()[0].split('@')[0][:200])
    return ('bot', 'текст')


def identity(log):
    if log.user_id:
        return f'u{log.user_id}'
    if log.source == 'bot' and log.telegram_id:
        return f't{log.telegram_id}'
    sess = (log.detail or {}).get('session')
    if log.source == 'web' and sess:
        return f's{sess}'
    return None


def default_gap() -> int:
    return int(dc.get_const(SESSION_GAP_CONST, SESSION_GAP_DEFAULT) or SESSION_GAP_DEFAULT)


def update_new_logs():
    """Обрабатывает события после курсора. Возвращает число обработанных событий."""
    _fill_missing_roles()
    gap = datetime.timedelta(minutes=default_gap())
    total = 0
    while True:
        logs = dc.interactions_since(dc.get_journey_cursor(), BATCH)
        if not logs:
            return total
        with dc.journey_atomic():
            _process(logs, gap)
            dc.set_journey_cursor(logs[-1].pk)
        total += len(logs)


def _fill_missing_roles():
    """Шагам, сохранённым до миграции 0088 без роли, — текущая роль человека."""
    while True:
        by_user = dc.journey_steps_without_role(BATCH)
        if not by_user:
            return
        for uid, pks in by_user.items():
            user = dc.user_by_pk(uid) if uid else None
            dc.set_journey_steps_role(pks, roles.full_role_slug(user))


def _process(logs, gap):
    """Повтор того же шага в пределах порога из `Const` (перезагрузка) — не новый шаг."""
    last = {}       # ident -> (source, step, at)
    role_cache = {}
    steps = []
    for log in logs:
        step = normalize_step(log)
        ident = identity(log)
        if step is None or ident is None:
            continue
        at = log.created_at
        if ident not in last:
            prev = dc.last_journey_step(ident)
            last[ident] = (prev.source, prev.step, prev.at) if prev else None
        prev = last[ident]
        if prev and prev[:2] == step and at - prev[2] <= gap:
            continue
        if log.user_id not in role_cache:
            role_cache[log.user_id] = roles.full_role_slug(log.user) if log.user_id else 'guest'
        steps.append({'ident': ident, 'user_id': log.user_id, 'source': step[0], 'step': step[1],
                      'at': at, 'role': role_cache[log.user_id]})
        last[ident] = (step[0], step[1], at)
    if steps:
        dc.create_journey_steps(steps)


# --- Сессии и граф -----------------------------------------------------------------------------

def parse_gap(raw) -> int:
    """Порог разрыва сессии в минутах из query; мусор/0 → значение из `Const`."""
    try:
        val = int(str(raw).strip())
    except (TypeError, ValueError):
        return default_gap()
    return val if 0 < val <= GAP_MAX else default_gap()


def gap_choices():
    """Варианты порога для интерфейса (+ значение из `Const`, если его нет в списке)."""
    d = default_gap()
    items = list(GAP_CHOICES)
    if d not in dict(items):
        items.append((d, f'{d} мин (настройка)'))
    return sorted(items), d


def split_sessions(steps, gap_min):
    """steps — [(source, step, at)] одного человека по времени → список сессий: пауза
    больше `gap_min` минут начинает новую."""
    gap = datetime.timedelta(minutes=gap_min)
    sessions = []
    for st in steps:
        if not sessions or st[2] - sessions[-1][-1][2] > gap:
            sessions.append([])
        sessions[-1].append(st)
    return sessions


def _filters(values, allowed):
    allowed = {k for k, _ in allowed}
    return [v for v in values if v in allowed]


def graph_data(role_list, source_list, date_from, date_to, gap_min=None, top=TOP_EDGES):
    """Узлы и рёбра (с числами) для выбранных ролей/площадок (пусто = все) и порога сессии."""
    role_list = sorted(set(_filters(role_list, ROLES)))
    source_list = sorted(set(_filters(source_list, SOURCES))) or [k for k, _ in SOURCES]
    gap_min = gap_min or default_gap()
    raw_key = '|'.join(map(str, (dc.get_journey_cursor(), role_list, source_list, date_from, date_to,
                                 gap_min, top, MAX_STEPS)))
    key = 'journey_graph:' + hashlib.md5(raw_key.encode()).hexdigest()
    cached = cache.get(key)
    if cached is not None:
        return cached
    data = _build_graph(role_list, set(source_list), date_from, date_to, gap_min, top)
    cache.set(key, data, CACHE_TTL)
    return data


def _build_graph(role_list, sources, date_from, date_to, gap_min, top):
    rows = dc.journey_steps_rows(date_from, date_to, role_list, MAX_STEPS + 1)
    truncated = len(rows) > MAX_STEPS
    rows = rows[:MAX_STEPS]
    rows.sort(key=lambda r: (r[0], r[3]))
    by_ident = {}
    for ident, source, step, at in rows:
        by_ident.setdefault(ident, []).append((source, step, at))

    edges, visits, n_sessions = {}, {}, 0

    def bump(k):
        edges[k] = edges.get(k, 0) + 1

    for steps in by_ident.values():
        for sess in split_sessions(steps, gap_min):
            seq = []
            for source, step, _at in sess:
                node = f'{source}:{step}'
                if not seq or seq[-1][1] != node:
                    seq.append((source, node))
            for source, node in seq:
                if source in sources:
                    visits[node] = visits.get(node, 0) + 1
            for (s1, a), (s2, b) in zip(seq, seq[1:]):
                if s1 in sources and s2 in sources:
                    bump((a, b))
            shown = [node for source, node in seq if source in sources]
            if shown:
                n_sessions += 1
                bump((ENTRY_ID, shown[0]))
                bump((shown[-1], EXIT_ID))

    ranked = sorted(edges.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    nodes = {}
    out_edges = []
    for (a, b), n in ranked:
        for node in (a, b):
            if node not in nodes:
                nodes[node] = _node(node, visits, n_sessions)
        cross = (nodes[a]['kind'] == 'step' and nodes[b]['kind'] == 'step'
                 and nodes[a]['source'] != nodes[b]['source'])
        kind = 'entry' if a == ENTRY_ID else 'exit' if b == EXIT_ID else 'step'
        out_edges.append({'from': a, 'to': b, 'count': n, 'cross': cross, 'kind': kind})
    return {'nodes': list(nodes.values()), 'edges': out_edges, 'sessions': n_sessions,
            'gap_min': gap_min, 'truncated': truncated, 'steps': len(rows)}


def _node(node_id, visits, n_sessions):
    if node_id == ENTRY_ID:
        return {'id': node_id, 'kind': 'entry', 'source': '', 'label': 'Вход', 'count': n_sessions}
    if node_id == EXIT_ID:
        return {'id': node_id, 'kind': 'exit', 'source': '', 'label': 'Выход', 'count': n_sessions}
    source, label = node_id.split(':', 1)
    return {'id': node_id, 'kind': 'step', 'source': source, 'label': label, 'count': visits.get(node_id, 0)}


def person_sessions(user_id, date_from, date_to, gap_min=None):
    """Путь человека: сессии (по выбранному порогу) с шагами по времени."""
    gap_min = gap_min or default_gap()
    rows = dc.person_journey_steps(user_id, date_from, date_to, PERSON_LIMIT + 1)
    truncated = len(rows) > PERSON_LIMIT
    steps = [(s.source, s.step, s.at) for s in rows[:PERSON_LIMIT]]
    out = []
    for sess in split_sessions(steps, gap_min):
        start, end = timezone.localtime(sess[0][2]), timezone.localtime(sess[-1][2])
        out.append({
            'start': start.strftime('%d.%m.%Y %H:%M'), 'end': end.strftime('%d.%m.%Y %H:%M'),
            'minutes': int((end - start).total_seconds() // 60),
            'steps': [{'at': timezone.localtime(at).strftime('%d.%m.%Y %H:%M:%S'), 'source': source, 'step': step,
                       'sec': int((at - sess[0][2]).total_seconds())}
                      for source, step, at in sess],
        })
    return {'sessions': out, 'gap_min': gap_min, 'truncated': truncated}


def parse_range(raw_from, raw_to, default_days=30):
    """ISO-даты из query → (date_from, date_to); по умолчанию последние `default_days` дней."""
    today = timezone.localdate()
    def one(raw, default):
        try:
            return datetime.date.fromisoformat((raw or '')[:10])
        except ValueError:
            return default
    return one(raw_from, today - datetime.timedelta(days=default_days)), one(raw_to, today)
