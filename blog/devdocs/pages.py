"""Паспорта экранов: по файлу ``documentation/pages/<url-name>.md`` на каждый экран.

«Экран» — именованный маршрут, вьюха которого рендерит полноценный шаблон
(не partial, не demo, не PDF). Паспорт (верхний блок между маркерами) собирается
из кода: маршрут, вьюха, шаблоны, доступ, компоненты, сервисы, пути CJM, входящие
и исходящие ссылки. Ручной текст ниже паспорта генератор не трогает.
"""
import ast
import json
import re
from functools import lru_cache
from pathlib import Path

from django.conf import settings

from . import components
from .markers import merge_generated, write_if_changed
from .surface import iter_urls

BASE = Path(settings.BASE_DIR)
DOCS = BASE / "documentation" / "pages"
JOURNEYS = BASE / "documentation" / "journeys"
URL_TAG = re.compile(r"""{%\s*url\s+['"]([\w:.-]+)['"]""")
NOT_SCREEN = ("blog/partials/", "demo/", "partials/")
ROLE_CHECK = re.compile(r"^(is_|has_|can_|.*_required$|require_)")

SKELETON = """# {title}

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
"""


def doc_path(name):
    return DOCS / f"{name.replace(':', '.')}.md"


def name_of(path):
    return Path(path).stem.replace(".", ":")


@lru_cache(maxsize=None)
def _module_ast(module):
    rel = module.replace(".", "/")
    for cand in (BASE / f"{rel}.py", BASE / rel / "__init__.py"):
        if cand.exists():
            return cand.relative_to(BASE).as_posix(), ast.parse(cand.read_text(encoding="utf-8"))
    return None, None


def _find(tree, qualname):
    body, node = tree.body, None
    for part in qualname.split("."):
        node = next((n for n in body if isinstance(
            n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == part), None)
        if node is None:
            return None
        body = node.body
    return node


def _name(expr):
    if isinstance(expr, ast.Call):
        expr = expr.func
    if isinstance(expr, ast.Name):
        return expr.id
    if isinstance(expr, ast.Attribute):
        return expr.attr
    return None


@lru_cache(maxsize=None)
def _role_checks():
    """Проверки прав (`can_*`/`is_*`/`has_*`), объявленные в blog/services/* — ACL живёт там."""
    out = set()
    for p in (BASE / "blog" / "services").glob("*.py"):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        out |= {n.name for n in tree.body if isinstance(n, ast.FunctionDef)
                and re.match(r"^(can_|is_|has_)", n.name)}
    return out


@lru_cache(maxsize=None)
def _pool_index():
    """публичное имя → модуль-пул (для ссылок на documentation/components/py)."""
    out = {}
    for pkg, p in components._py_modules():
        for node in ast.parse(p.read_text(encoding="utf-8")).body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                out.setdefault(node.name, f"{pkg.split('/')[-1]}.{p.stem}")
    return out


def _view_facts(viewkey):
    module, _, qual = viewkey.rpartition(".")
    rel, tree = _module_ast(module)
    node = _find(tree, qual) if tree else None
    while node is None and "." in module:  # класс-вьюха: qualname внутри модуля
        module, _, head = module.rpartition(".")
        qual = f"{head}.{qual}"
        rel, tree = _module_ast(module)
        node = _find(tree, qual) if tree else None
    if node is None:
        return {"file": None, "line": None, "templates": [], "access": [], "calls": set()}
    tpls, calls = [], set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) \
                and sub.value.endswith(".html") and "/" in sub.value and sub.value not in tpls:
            tpls.append(sub.value)
        elif isinstance(sub, ast.Call) and _name(sub):
            calls.add(_name(sub))
    decos = [_name(d) for d in getattr(node, "decorator_list", []) if _name(d)]
    access = [d for d in decos if ROLE_CHECK.match(d) or "login" in d or "permission" in d]
    access += sorted(c for c in calls & _role_checks() if c not in access)
    return {"file": rel, "line": node.lineno, "templates": tpls, "access": access, "calls": calls}


@lru_cache(maxsize=None)
def _journey_index():
    out = {}
    for f in sorted(JOURNEYS.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for n in data.get("nodes", []):
            url = (n.get("anchor") or {}).get("url")
            if url:
                out.setdefault(url, []).append((f.stem, n.get("title", n["id"]), data.get("title", f.stem)))
    return out


def screens():
    """Список экранов с фактами для паспорта, отсортированный по имени."""
    out = []
    for name, route, viewkey in iter_urls():
        facts = _view_facts(viewkey)
        main = [t for t in facts["templates"]
                if not t.startswith(NOT_SCREEN) and "pdf" not in t and not t.endswith(".txt")]
        if not main:
            continue
        closure = []
        for t in main:
            closure += [x for x in components.template_closure(t) if x not in closure]
        comps = set()
        links = set()
        for t in closure:
            src = components.read_template(t) or ""
            comps |= components.detect(src)
            links.update(URL_TAG.findall(src))
        pools = _pool_index()
        services = sorted({f"{c} → {pools[c]}" for c in facts["calls"] if c in pools})
        out.append({
            "name": name, "route": route, "view": viewkey, "file": facts["file"], "line": facts["line"],
            "templates": main, "closure": closure, "access": facts["access"],
            "components": sorted(comps), "services": services, "links_out": sorted(links - {name}),
            "journeys": _journey_index().get(name, []),
        })
    out.sort(key=lambda s: s["name"])
    return out


ACCESS_MATRIX = BASE / "documentation" / "generated" / "access-matrix.md"


def measured_access():
    """url-name → «Гость 🔒 · Волонтёр ⛔ · …» из снимка blog/tests/test_access_matrix.py."""
    if not ACCESS_MATRIX.exists():
        return {}
    lines = ACCESS_MATRIX.read_text(encoding="utf-8").splitlines()
    head = next((ln for ln in lines if ln.startswith("| Экран |")), None)
    if not head:
        return {}
    roles = [c.strip() for c in head.strip("|").split("|")[1:]]
    out = {}
    for ln in lines:
        m = re.match(r"\| \[`([^`]+)`\]", ln)
        if m:
            cells = [c.strip() for c in ln.strip("|").split("|")[1:]]
            out[m.group(1)] = " · ".join(f"{r} {c}" for r, c in zip(roles, cells))
    return out


def _incoming(all_screens):
    inc = {}
    for s in all_screens:
        for target in s["links_out"]:
            inc.setdefault(target, []).append(s["name"])
    return inc


def _link(name, known):
    return f"[`{name}`]({name.replace(':', '.')}.md)" if name in known else f"`{name}`"


def _block(s, known, incoming, measured=None):
    comp = ", ".join(
        f"[{c}](../components/ui/{c}.md)" + (" ⛔" if components.REGISTRY[c].status == "deprecated" else "")
        for c in s["components"]) or "—"
    svc = "<br>".join(
        f"`{x.split(' → ')[0]}` ([{x.split(' → ')[1]}](../components/py/{x.split(' → ')[1]}.md))"
        for x in s["services"]) or "—"
    jour = "<br>".join(f"[{t}](../journeys/{slug}.html) — «{node}»" for slug, node, t in s["journeys"]) \
        or "⚠ экран не входит ни в один путь CJM"
    rows = [
        "| | |", "|---|---|",
        f"| URL | `{s['name']}` → `{s['route']}` |",
        f"| Вьюха | `{s['view']}` (`{s['file']}:{s['line']}`) |",
        f"| Шаблоны | " + "<br>".join(f"`{t}`" for t in s["closure"]) + " |",
        f"| Доступ | " + (", ".join(f"`{a}`" for a in s["access"]) or "без проверок в коде вьюхи") + " |",
        f"| Доступ по ролям (измерено) | " + ((measured or {}).get(s["name"])
                                             or "нет в [матрице](../generated/access-matrix.md)") + " |",
        f"| Компоненты | {comp} |",
        f"| Сервисы и данные | {svc} |",
        f"| Пути CJM | {jour} |",
        f"| Откуда ведут ссылки | " + (", ".join(_link(x, known) for x in sorted(set(incoming.get(s['name'], [])))) or "—") + " |",
        f"| Куда ведёт | " + (", ".join(_link(x, known) for x in s["links_out"]) or "—") + " |",
    ]
    return "\n".join(rows)


def _filled(text):
    """Есть ли ручной текст хотя бы в одном разделе после паспорта."""
    tail = text.split("<!-- generated:end -->")[-1]
    body = [ln for ln in tail.splitlines() if ln.strip() and not ln.startswith("#")]
    return bool(body)


def sync(dry_run=False):
    """Обновить паспорта и индекс. Возвращает список изменённых файлов."""
    changed = []
    all_screens = screens()
    known = {s["name"] for s in all_screens}
    incoming = _incoming(all_screens)
    measured = measured_access()
    index_rows = []
    for s in all_screens:
        path = doc_path(s["name"])
        text = path.read_text(encoding="utf-8") if path.exists() else SKELETON.format(title=s["route"])
        new = merge_generated(text, _block(s, known, incoming, measured))
        write_if_changed(path, new, dry_run, changed)
        title = new.split("\n", 1)[0].lstrip("# ").strip()
        area = (s["file"] or "").replace("blog/views/", "").replace(".py", "")
        index_rows.append(
            f"| {area} | [{title}]({path.name}) | `{s['route']}` | {len(s['journeys']) or '⚠ 0'} "
            f"| {'✅' if _filled(new) else '— только паспорт'} |")
    filled = sum(1 for r in index_rows if "✅" in r)
    block = "\n".join([
        f"Экранов: **{len(index_rows)}**, с описанием: **{filled}**, "
        f"вне путей CJM: **{sum(1 for s in all_screens if not s['journeys'])}**.", "",
        "| Раздел | Страница | Маршрут | В путях CJM | Описание |", "|---|---|---|---|---|",
        *sorted(index_rows)])
    path = DOCS / "README.md"
    text = path.read_text(encoding="utf-8") if path.exists() else (
        "# Экраны платформы\n\nПо файлу на экран. Паспорт каждого файла генерирует "
        "`manage.py docs sync`; разделы ниже паспорта пишутся вручную или агентом.\n")
    write_if_changed(path, merge_generated(text, block), dry_run, changed)
    return changed
