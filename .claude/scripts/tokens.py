"""Расход токенов текущей сессии Claude Code — для записи в work-history (agent-workflow §7).

Источник — журнал сессии ~/.claude/projects/<проект>/<session>.jsonl (поле usage у
каждого ответа модели; повторы одного ответа при стриминге схлопываются по message.id;
субагенты из <session>/subagents/*.jsonl учитываются).

    python .claude/scripts/tokens.py --mark          # метка начала задачи (UTC), запомни её
    python .claude/scripts/tokens.py --since <метка> # расход на задачу с этой метки
    python .claude/scripts/tokens.py                 # весь запрос: с последнего промта пользователя
    python .claude/scripts/tokens.py --prompts 2     # с предпоследнего промта (запрос + обсуждение)
    python .claude/scripts/tokens.py --session       # вся сессия
    python .claude/scripts/tokens.py --since A --until B  # отрезок (задним числом)
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys


def _project_dir():
    slug = re.sub(r'[^A-Za-z0-9]', '-', os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
    return os.path.join(os.path.expanduser('~'), '.claude', 'projects', slug)


def _transcript(path=None):
    if path:
        return path
    files = glob.glob(os.path.join(_project_dir(), '*.jsonl'))
    if not files:
        sys.exit(f'Журналы сессий не найдены в {_project_dir()}')
    return max(files, key=os.path.getmtime)


def _lines(path):
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def _is_prompt(rec):
    """Настоящий промт человека, а не результат инструмента/служебная вставка."""
    if rec.get('type') != 'user' or rec.get('isSidechain') or rec.get('isMeta'):
        return False
    content = (rec.get('message') or {}).get('content')
    if isinstance(content, list):
        texts = [c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text']
        if any(isinstance(c, dict) and c.get('type') == 'tool_result' for c in content):
            return False
        content = ' '.join(texts)
    if isinstance(content, str):
        text = content.strip()
        return bool(text) and not text.startswith(('[Request interrupted', '<command-', '<local-command', 'Stop hook feedback', '<task-notification', '<system-reminder', '[SYSTEM NOTIFICATION'))
    return False


def _ts(rec):
    raw = rec.get('timestamp')
    return dt.datetime.fromisoformat(raw.replace('Z', '+00:00')) if raw else None


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--transcript')
    ap.add_argument('--mark', action='store_true', help='напечатать метку времени для начала задачи')
    ap.add_argument('--since', help='ISO-время начала (из --mark)')
    ap.add_argument('--until', help='ISO-время конца (для записи задним числом)')
    ap.add_argument('--prompts', type=int, default=1, help='считать с N-го с конца промта пользователя')
    ap.add_argument('--session', action='store_true')
    a = ap.parse_args()

    if a.mark:
        print(dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
        return

    path = _transcript(a.transcript)
    records = list(_lines(path))
    sub = os.path.join(os.path.splitext(path)[0], 'subagents')
    for extra in glob.glob(os.path.join(sub, '*.jsonl')):
        records.extend(_lines(extra))

    start = None
    if a.since:
        start = dt.datetime.fromisoformat(a.since.replace('Z', '+00:00'))
    elif not a.session:
        prompts = sorted(t for t in (_ts(r) for r in records if _is_prompt(r)) if t)
        if prompts:
            start = prompts[-min(a.prompts, len(prompts))]

    end = dt.datetime.fromisoformat(a.until.replace('Z', '+00:00')) if a.until else None
    seen, tot = set(), dict(inp=0, cache_read=0, cache_write=0, out=0, calls=0)
    for rec in records:
        if rec.get('type') != 'assistant':
            continue
        t = _ts(rec)
        if start and (not t or t < start):
            continue
        if end and t and t >= end:
            continue
        msg = rec.get('message') or {}
        key = msg.get('id') or rec.get('requestId') or rec.get('uuid')
        if key in seen:
            continue
        seen.add(key)
        u = msg.get('usage') or {}
        tot['inp'] += u.get('input_tokens', 0)
        tot['cache_read'] += u.get('cache_read_input_tokens', 0)
        tot['cache_write'] += u.get('cache_creation_input_tokens', 0)
        tot['out'] += u.get('output_tokens', 0)
        tot['calls'] += 1
    total = tot['inp'] + tot['cache_read'] + tot['cache_write'] + tot['out']
    k = lambda n: f'{n / 1000:.1f}k' if n >= 1000 else str(n)
    since = start.strftime('%Y-%m-%d %H:%M UTC') if start else 'начала сессии'
    print(f'Токены (с {since}, {tot["calls"]} ответов модели): всего {k(total)} — '
          f'вывод {k(tot["out"])}, вход {k(tot["inp"])}, кэш-чтение {k(tot["cache_read"])}, '
          f'кэш-запись {k(tot["cache_write"])}')


if __name__ == '__main__':
    main()
