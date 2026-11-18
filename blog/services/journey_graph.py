"""REQ-STAT-002: граф пользовательских путей (теханалитика).

Источник — `InteractionLog` (сырые логи не меняются). Инкрементально (курсор) превращаем
действия в шаги человека и считаем переходы «шаг → шаг» по дням и ролям.

Ограничения: роль — ТЕКУЩАЯ на момент пересчёта (прошлые роли не восстанавливаются);
гость сайта отслеживается по ключу сессии (не по IP), бот без профиля — по telegram_id;
один человек с разными идентичностями (гость → вошёл) в одну цепочку не склеивается.
"""
import datetime

from django.urls import Resolver404, resolve
from django.utils import timezone

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger
from blog.services import roles

logger = get_web_logger(__name__)

SESSION_GAP_CONST = 'journey_session_gap_min'
SESSION_GAP_DEFAULT = 30
BATCH = 5000
ROLES = [('guest', 'Гость'), ('volunteer', 'Волонтёр'), ('temp_team_lead', 'Временный тимлид'),
         ('team_leader', 'Тимлид'), ('hq', 'Штаб'), ('manager', 'Менеджер'), ('tech_admin', 'Техадмин')]
SOURCES = [('web', 'Сайт'), ('bot', 'Бот')]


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


def update_new_logs():
    """Обрабатывает события после курсора. Возвращает число обработанных событий."""
    gap = datetime.timedelta(minutes=dc.get_const(SESSION_GAP_CONST, SESSION_GAP_DEFAULT))
    total = 0
    while True:
        logs = dc.interactions_since(dc.get_journey_cursor(), BATCH)
        if not logs:
            return total
        with dc.journey_atomic():
            _process(logs, gap)
            dc.set_journey_cursor(logs[-1].pk)
        total += len(logs)


def _process(logs, gap):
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
            continue  # повторная загрузка того же шага — не переход
        if prev and at - prev[2] <= gap:
            if log.user_id not in role_cache:
                role_cache[log.user_id] = roles.full_role_slug(log.user) if log.user_id else 'guest'
            dc.add_journey_edge(timezone.localtime(at).date(), role_cache[log.user_id],
                                prev[0], prev[1], step[0], step[1])
        steps.append({'ident': ident, 'user_id': log.user_id, 'source': step[0], 'step': step[1], 'at': at})
        last[ident] = (step[0], step[1], at)
    if steps:
        dc.create_journey_steps(steps)


def _filters(values, allowed):
    allowed = {k for k, _ in allowed}
    return [v for v in values if v in allowed]


def graph_data(role_list, source_list, date_from, date_to, top=60):
    """Узлы и рёбра для выбранных ролей/площадок (пусто = все). Площадка фильтрует узлы:
    ребро остаётся, если ОБА конца в выбранных площадках; при выборе бота и сайта виден переход бот → сайт."""
    role_list = _filters(role_list, ROLES)
    source_list = _filters(source_list, SOURCES)
    qs = dc.journey_edges_qs().filter(day__gte=date_from, day__lte=date_to)
    if role_list:
        qs = qs.filter(role__in=role_list)
    if source_list:
        qs = qs.filter(from_source__in=source_list, to_source__in=source_list)
    agg = {}
    for r in qs.values('from_source', 'from_step', 'to_source', 'to_step', 'count'):
        k = (r['from_source'], r['from_step'], r['to_source'], r['to_step'])
        agg[k] = agg.get(k, 0) + r['count']
    ranked = sorted(agg.items(), key=lambda kv: -kv[1])[:top]
    edges, nodes = [], {}
    for (fs, f, ts, t), n in ranked:
        edges.append({'from': f'{fs}:{f}', 'to': f'{ts}:{t}', 'count': n, 'cross': fs == 'bot' and ts == 'web'})
        nodes.setdefault(f'{fs}:{f}', {'id': f'{fs}:{f}', 'source': fs, 'label': f})
        nodes.setdefault(f'{ts}:{t}', {'id': f'{ts}:{t}', 'source': ts, 'label': t})
    return {'nodes': list(nodes.values()), 'edges': edges}


def person_path(user_id, date_from, date_to, limit=500):
    from django.db.models import Q
    qs = dc.journey_steps_qs().filter(Q(user_id=user_id) | Q(ident=f'u{user_id}'),
                                      at__date__gte=date_from, at__date__lte=date_to).order_by('at', 'pk')[:limit]
    return [{'at': timezone.localtime(s.at).strftime('%d.%m.%Y %H:%M'), 'source': s.source, 'step': s.step}
            for s in qs]


def parse_range(raw_from, raw_to, default_days=30):
    """ISO-даты из query → (date_from, date_to); по умолчанию последние `default_days` дней."""
    today = timezone.localdate()
    def one(raw, default):
        try:
            return datetime.date.fromisoformat((raw or '')[:10])
        except ValueError:
            return default
    return one(raw_from, today - datetime.timedelta(days=default_days)), one(raw_to, today)
