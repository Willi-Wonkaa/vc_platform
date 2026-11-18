"""Поверхность Telegram-бота: команды, кнопки меню, колбэки — из декораторов aiogram.

Триггеры (ключи ``anchor.bot`` в деревьях CJM):
  ``/events``          — ``Command('events')``, ``CommandStart()`` → ``/start``;
  ``btn:HELP_BUTTON``  — ``F.text == kb.HELP_BUTTON`` (кнопка нижнего меню);
  ``text:…``           — ``F.text == '…'`` (кнопка, заданная строкой);
  ``cb:apply:``        — ``F.data.startswith('apply:')`` / ``F.data == '…'`` (инлайн-кнопка).

Паспорта команд и кнопок меню — ``documentation/bot/<триггер>.md`` (ручной текст не затирается),
индекс со всеми триггерами — ``documentation/bot/README.md``.
"""
import ast
from pathlib import Path

from django.conf import settings

from .markers import merge_generated, write_if_changed

BASE = Path(settings.BASE_DIR)
HANDLERS = BASE / "tg_bot" / "handlers"
DOCS = BASE / "documentation" / "bot"
TEXTS = BASE / "tg_bot" / "templates_text"


def _const(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _trigger(deco):
    """Декоратор хендлера → строка-триггер или None."""
    if not (isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute)
            and deco.func.attr in ("message", "callback_query") and deco.args):
        return None
    f = deco.args[0]
    if isinstance(f, ast.Call) and isinstance(f.func, ast.Name):
        if f.func.id == "Command" and f.args and _const(f.args[0]):
            return "/" + _const(f.args[0])
        if f.func.id == "CommandStart":
            return "/start"
    # F.data.startswith('x')
    if isinstance(f, ast.Call) and isinstance(f.func, ast.Attribute) and f.func.attr == "startswith" \
            and f.args and _const(f.args[0]):
        return "cb:" + _const(f.args[0])
    if isinstance(f, ast.Compare) and len(f.comparators) == 1 and isinstance(f.left, ast.Attribute):
        field, right = f.left.attr, f.comparators[0]
        if field == "data" and _const(right):
            return "cb:" + _const(right)
        if field == "text":
            if isinstance(right, ast.Attribute):
                return "btn:" + right.attr
            if _const(right):
                return "text:" + _const(right)
    return None


def _call_names(fn):
    out = set()
    for c in ast.walk(fn):
        if isinstance(c, ast.Call):
            f = c.func
            out.add(f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None))
    return out - {None}


def _render_keys(fn):
    keys = []
    for c in ast.walk(fn):
        if isinstance(c, ast.Call) and getattr(c.func, "id", getattr(c.func, "attr", None)) == "render" \
                and c.args and _const(c.args[0]) and _const(c.args[0]) not in keys:
            keys.append(_const(c.args[0]))
    return keys


def entries():
    """Все триггеры бота: [{trigger, handler, file, line, doc, texts, emits, checks}]."""
    raw = []
    for p in sorted(HANDLERS.glob("*.py")):
        rel = p.relative_to(BASE).as_posix()
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            consts = {_const(n) for n in ast.walk(fn) if _const(n)}
            doc = (ast.get_docstring(fn) or "").strip().split("\n\n")[0].replace("\n", " ")
            calls = _call_names(fn)
            for deco in fn.decorator_list:
                trig = _trigger(deco)
                if trig:
                    raw.append({"trigger": trig, "handler": fn.name, "file": rel, "line": fn.lineno,
                                "doc": doc, "texts": _render_keys(fn), "consts": consts,
                                "checks": sorted(c for c in calls if c.startswith(("is_", "can_", "has_")))})
    prefixes = sorted({e["trigger"][3:] for e in raw if e["trigger"].startswith("cb:")}, key=len, reverse=True)
    for e in raw:  # колбэки, которые хендлер кладёт в кнопки (по известным префиксам)
        emits = set()
        for s in e.pop("consts"):
            for pre in prefixes:
                if s.startswith(pre):
                    emits.add("cb:" + pre)
                    break
        e["emits"] = sorted(emits - {e["trigger"]})
    raw.sort(key=lambda e: (e["trigger"], e["file"], e["line"]))
    return raw


def anchor_names():
    return {e["trigger"] for e in entries()}


def _slug(trigger):
    kind, _, rest = trigger.partition(":") if not trigger.startswith("/") else ("cmd", "", trigger[1:])
    safe = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in rest).strip("_")
    return f"{kind}.{safe or 'x'}"


SKELETON = """# {title}

## Зачем

## Что видит пользователь

## Бизнес-правила

## UX: известные проблемы и идеи
"""


def _block(trigger, items, by_trigger, journeys_idx):
    rows = ["| | |", "|---|---|", f"| Триггер | `{trigger}` |"]
    for e in items:
        rows.append(f"| Хендлер | `{e['handler']}` (`{e['file']}:{e['line']}`) |")
    texts = sorted({k for e in items for k in e["texts"]})
    rows.append("| Тексты | " + ("<br>".join(f"`templates_text/{k}.txt`" for k in texts) or "—") + " |")
    checks = sorted({c for e in items for c in e["checks"]})
    rows.append("| Проверки доступа | " + (", ".join(f"`{c}`" for c in checks) or "—") + " |")
    emits = sorted({x for e in items for x in e["emits"]})
    rows.append("| Кнопки ведут в | " + (", ".join(
        f"`{x}` → `{by_trigger[x][0]['handler']}`" for x in emits if x in by_trigger) or "—") + " |")
    jour = journeys_idx.get(trigger, [])
    rows.append("| Пути CJM | " + ("<br>".join(f"[{t}](../journeys/{s}.html) — «{n}»" for s, n, t in jour)
                                  or "⚠ не входит ни в один путь CJM") + " |")
    if items[0]["doc"]:
        rows += ["", f"> {items[0]['doc']}"]
    return "\n".join(rows)


def _journeys_index():
    import json
    out = {}
    for f in sorted((BASE / "documentation" / "journeys").glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for n in data.get("nodes", []):
            b = (n.get("anchor") or {}).get("bot")
            if b:
                out.setdefault(b, []).append((f.stem, n.get("title", n["id"]), data.get("title", f.stem)))
    return out


def sync(dry_run=False):
    changed = []
    all_entries = entries()
    by_trigger = {}
    for e in all_entries:
        by_trigger.setdefault(e["trigger"], []).append(e)
    jidx = _journeys_index()
    index = ["| Триггер | Хендлер | Описание | В путях CJM |", "|---|---|---|---|"]
    for trig, items in by_trigger.items():
        documented = not trig.startswith("cb:")  # колбэки описываются в паспорте команды, откуда пришли
        name = f"[`{trig}`]({_slug(trig)}.md)" if documented else f"`{trig}`"
        index.append(f"| {name} | `{items[0]['handler']}` | {items[0]['doc'][:120].replace('|', '/') or '—'} "
                     f"| {len(jidx.get(trig, [])) or '—'} |")
        if not documented:
            continue
        path = DOCS / f"{_slug(trig)}.md"
        text = path.read_text(encoding="utf-8") if path.exists() else SKELETON.format(title=trig)
        write_if_changed(path, merge_generated(text, _block(trig, items, by_trigger, jidx)), dry_run, changed)
    path = DOCS / "README.md"
    text = path.read_text(encoding="utf-8") if path.exists() else (
        "# Экраны Telegram-бота\n\nКоманды и кнопки меню — по файлу на каждую; инлайн-колбэки "
        "описаны в паспорте команды, где появляются их кнопки. Генерирует `manage.py docs sync` "
        "(`blog/devdocs/bot.py`).\n")
    block = f"Триггеров: **{len(by_trigger)}**.\n\n" + "\n".join(index)
    write_if_changed(path, merge_generated(text, block), dry_run, changed)
    return changed
