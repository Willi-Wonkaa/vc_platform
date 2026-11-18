"""Stop-хук: агент не заканчивает ответ, нарушив рабочий цикл проекта (agent-workflow §1, §2, §7).

Проверяет по журналу текущего запроса (с последнего промта пользователя):
  • ветка — dev;
  • все файлы, которые агент правил Edit/Write, закоммичены;
  • если правился код — дописан documentation/work-history.md (с токенами).
Нарушение → exit 2: Claude получает причину и доделывает. Срабатывает один раз за ответ
(stop_hook_active), так что если коммит сейчас неуместен (ждёшь ответа пользователя,
пользователь попросил не коммитить) — агент просто объясняет это и завершает.
"""
import json
import os
import re
import subprocess
import sys

EDIT_TOOLS = {'Edit', 'Write', 'MultiEdit', 'NotebookEdit'}
HISTORY = 'documentation/work-history.md'


def git(*args):
    r = subprocess.run(['git', *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout.rstrip()


def is_prompt(rec):
    if rec.get('type') != 'user' or rec.get('isSidechain') or rec.get('isMeta'):
        return False
    content = (rec.get('message') or {}).get('content')
    if isinstance(content, list):
        if any(isinstance(c, dict) and c.get('type') == 'tool_result' for c in content):
            return False
        content = ' '.join(c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text')
    text = (content or '').strip() if isinstance(content, str) else ''
    return bool(text) and not text.startswith(('[Request interrupted', '<command-', '<local-command', 'Stop hook feedback', '<task-notification', '<system-reminder', '[SYSTEM NOTIFICATION'))


def edited_files(transcript):
    records = []
    with open(transcript, encoding='utf-8') as fh:
        for line in fh:
            try:
                records.append(json.loads(line))
            except ValueError:
                pass
    start = max((i for i, r in enumerate(records) if is_prompt(r)), default=0)
    since = records[start].get('timestamp') if records else None
    files = set()
    for rec in records[start:]:
        if rec.get('type') != 'assistant':
            continue
        for block in (rec.get('message') or {}).get('content') or []:
            if isinstance(block, dict) and block.get('type') == 'tool_use' and block.get('name') in EDIT_TOOLS:
                path = (block.get('input') or {}).get('file_path') or (block.get('input') or {}).get('notebook_path')
                if path:
                    files.add(path)
    return files, since


DOCS_SKIP = re.compile(r'docs-skip|без\s+(?:обновления\s+)?док|пропусти\s+док', re.I)


def user_skipped_docs(transcript):
    """Пользователь в текущем промте разрешил не обновлять доки («без доков», docs-skip)."""
    last = ''
    with open(transcript, encoding='utf-8') as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if is_prompt(rec):
                content = (rec.get('message') or {}).get('content')
                if isinstance(content, list):
                    content = ' '.join(c.get('text', '') for c in content if isinstance(c, dict))
                last = content or ''
    return bool(DOCS_SKIP.search(last))


def history_committed_since(since):
    """work-history дописан через Bash и закоммичен в рамках запроса — тоже считается."""
    if not since:
        return False
    out = git('log', f'--since={since}', '--name-only', '--format=', '--', HISTORY)
    return HISTORY in out


def main():
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if data.get('stop_hook_active'):
        return 0
    root = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    os.chdir(root)
    problems = []

    branch = git('rev-parse', '--abbrev-ref', 'HEAD').strip()
    if branch and branch != 'dev':
        problems.append(f'Текущая ветка «{branch}», а работать нужно в dev (agent-workflow §1).')

    transcript = data.get('transcript_path')
    files, since = edited_files(transcript) if transcript and os.path.exists(transcript) else (set(), None)
    rel = set()
    for path in files:
        try:
            r = os.path.relpath(path, root).replace('\\', '/')
        except ValueError:
            continue
        if not r.startswith('..'):
            rel.add(r)
    if rel:
        dirty = git('status', '--porcelain', '--', *sorted(rel)).splitlines()
        if dirty:
            names = ', '.join(line[3:] for line in dirty[:12])
            problems.append(f'Незакоммиченные файлы, которые ты правил: {names}. '
                            'Закоммить их поимённо и запушь dev (§2).')
        docs_inputs = {r for r in rel if r.startswith(('blog/', 'data_base/', 'tg_bot/', 'documentation/journeys/'))
                       and r.endswith(('.py', '.html', '.json'))}
        if docs_inputs and not user_skipped_docs(transcript):
            # Документация, связанная с кодом (documentation/docs-system.md): паспорта экранов,
            # каталог компонентов и HTML путей CJM должны совпадать с кодом.
            py = os.path.join(root, '.venv', 'Scripts', 'python.exe')
            r = subprocess.run([py if os.path.exists(py) else sys.executable, 'manage.py', 'docs', 'check'],
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
            if r.returncode:
                tail = (r.stderr.strip().splitlines() or [''])[-3:]
                problems.append('Документация отстала от кода: запусти `python manage.py docs sync`, '
                                'пересмотри ручные разделы затронутых pages/*.md и узлы journeys/*.json '
                                '(docs-system.md, «Агенту: обязательный цикл»), закоммить documentation/. '
                                + ' '.join(tail))
        code = {r for r in rel if r != HISTORY and not r.startswith('.claude/')}
        if code and HISTORY not in rel and not history_committed_since(since):
            problems.append('Правился код, но не дописан documentation/work-history.md: промт, тудушник, '
                            'итог, коммиты и токены по задачам + на весь запрос '
                            '(python .claude/scripts/tokens.py, §7).')

    if problems:
        print('Проверка правил проекта:\n- ' + '\n- '.join(problems) +
              '\nЕсли сейчас это неуместно (ждёшь ответа пользователя или он просил не коммитить) — '
              'прямо скажи об этом в ответе и заверши.', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
