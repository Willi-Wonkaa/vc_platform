"""Каталог оповещений: функции, которые сами отправляют пользователю сообщение.

Оповещение — функция в ``blog/services`` или ``tg_bot`` (кроме хендлеров — там ответы
на действие пользователя), которая напрямую вызывает отправку: ``notify_user``,
``enqueue``, ``notify_event_staff``, ``create_outbox`` или ``send_message``.
Для каждой собираем: кому (первая строка docstring), образец текста (строковые
константы из тела) и триггеры — кто её вызывает. Результат — ``documentation/notifications.md``.
"""
import ast
from pathlib import Path

from django.conf import settings

from .markers import merge_generated, write_if_changed

BASE = Path(settings.BASE_DIR)
DOC = BASE / "documentation" / "notifications.md"
SINKS = {"notify_user", "enqueue", "notify_event_staff", "create_outbox", "send_message"}
SCAN = ("blog/services", "tg_bot")
CALLER_ROOTS = ("blog", "tg_bot", "data_base", "ops_bot")
SKIP = ("/handlers/", "/tests/", "/migrations/", "/devdocs/")

SKELETON = """# Оповещения пользователям

Всё, что платформа присылает человеку сама (не в ответ на его действие в боте).
Это отдельный путь пользователя: деревья с каналом `notify` в `journeys/`
описывают, как человек переживает эти сообщения.
"""


def _call_name(node):
    f = node.func
    return f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)


def _functions(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield node


LOG_METHODS = {"debug", "info", "warning", "error", "exception", "critical"}
TEXTS = BASE / "tg_bot" / "templates_text"


def _render_keys(fn):
    """Ключи шаблонов текста: render('notify/approved', ...) → tg_bot/templates_text/notify/approved.txt."""
    keys = []
    for c in ast.walk(fn):
        if isinstance(c, ast.Call) and _call_name(c) == "render" and c.args \
                and isinstance(c.args[0], ast.Constant) and isinstance(c.args[0].value, str):
            if c.args[0].value not in keys:
                keys.append(c.args[0].value)
    return keys


def _template_text(key):
    p = TEXTS / f"{key}.txt"
    return " ".join(p.read_text(encoding="utf-8").split()) if p.exists() else ""


def _sample(fn, keys):
    parts = [t for t in (_template_text(k) for k in keys) if t]
    log_args = set()
    for c in ast.walk(fn):
        if isinstance(c, ast.Call) and _call_name(c) in LOG_METHODS:
            log_args |= {id(x) for a in c.args for x in ast.walk(a)}
    doc = " ".join((ast.get_docstring(fn) or "").split())
    for sub in ast.walk(fn):
        if id(sub) in log_args:
            continue
        if isinstance(sub, ast.JoinedStr):
            text = "".join(v.value if isinstance(v, ast.Constant) else "{…}" for v in sub.values)
            for v in sub.values:
                log_args.add(id(v))
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            text = sub.value
        else:
            continue
        text = " ".join(text.split())
        if len(text) >= 15 and any(ord(ch) > 1000 for ch in text) and text not in parts and text not in doc:
            parts.append(text)
    return (" / ".join(parts[:2]))[:240]


def _py_files(roots):
    for root in roots:
        for p in sorted((BASE / root).rglob("*.py")):
            rel = p.relative_to(BASE).as_posix()
            if not any(s in f"/{rel}" for s in SKIP):
                yield rel, p


def catalog():
    found = []
    for rel, p in _py_files(SCAN):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        fns = {fn.name: fn for fn in _functions(tree)}
        calls = {n: {_call_name(c) for c in ast.walk(fn) if isinstance(c, ast.Call)} for n, fn in fns.items()}
        notifying = {n for n, cs in calls.items() if cs & SINKS and n not in SINKS}
        while True:  # приватные помощники файла, которые шлют, делают отправителями и их вызывающих
            more = {n for n, cs in calls.items() if cs & notifying and n not in notifying and n not in SINKS}
            if not more:
                break
            notifying |= more
        for name in sorted(notifying, key=lambda n: fns[n].lineno):
            if name.startswith("_"):
                continue
            fn = fns[name]
            keys = _render_keys(fn)
            for helper in sorted(calls[name] & notifying, key=lambda h: fns[h].lineno):
                keys += [k for k in _render_keys(fns[helper]) if k not in keys]
            doc = (ast.get_docstring(fn) or "").strip().split("\n\n")[0].replace("\n", " ")
            found.append({"name": name, "file": rel, "line": fn.lineno, "doc": doc, "texts": keys,
                          "sample": _sample(fn, keys), "triggers": []})
    names = {i["name"] for i in found}
    for rel, p in _py_files(CALLER_ROOTS):
        if "/tests/" in rel:
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for fn in _functions(tree):
            for c in ast.walk(fn):
                if not isinstance(c, ast.Call):
                    continue
                # прямой вызов f(...) или передача функции аргументом: to_thread(f), run(mod.f)
                refs = {_call_name(c)} | {a.id if isinstance(a, ast.Name) else a.attr
                                          for a in c.args if isinstance(a, (ast.Name, ast.Attribute))}
                for ref in refs & names:
                    for item in found:
                        if item["name"] == ref and not (item["file"] == rel and item["name"] == fn.name):
                            t = f"{rel}::{fn.name}"
                            if t not in item["triggers"]:
                                item["triggers"].append(t)
    for item in found:  # множества итерируются в случайном порядке — сортируем для стабильного diff
        item["triggers"].sort()
    found.sort(key=lambda i: (i["file"], i["line"]))
    return found


def _esc(s):
    return (s or "").replace("|", "\\|")


def sync(dry_run=False):
    items = catalog()
    lines = [f"Найдено оповещений: **{len(items)}**. Собирается из кода (`blog/devdocs/notifications.py`).", "",
             "| Оповещение | Кому и когда (docstring) | Образец текста | Кто вызывает |", "|---|---|---|---|"]
    for i in items:
        trig = "<br>".join(f"`{t}`" for t in i["triggers"]) or "⚠ вызовов не найдено"
        texts = "".join(f"<br>`templates_text/{k}.txt`" for k in i["texts"])
        lines.append(f"| `{i['name']}`<br>`{i['file']}:{i['line']}`{texts} | {_esc(i['doc']) or '—'} "
                     f"| {_esc(i['sample']) or '—'} | {trig} |")
    changed = []
    text = DOC.read_text(encoding="utf-8") if DOC.exists() else SKELETON
    write_if_changed(DOC, merge_generated(text, "\n".join(lines)), dry_run, changed)
    return changed
