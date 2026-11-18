"""Граф связей кода для агентов: кто кого вызывает, какие URL/шаблоны/тесты задеты.

Строится на лету по AST (без разметки и без внешних зависимостей), ~1 сек.

    manage.py codemap --impact recalc_user_aggregates   # что заденет правка функции
    manage.py codemap --impact X --depth 3              # глубже по цепочке вызывающих
    manage.py codemap --file blog/services/stats.py     # оглавление файла без чтения
    manage.py codemap --url event_detail                # URL-имя → вьюха → шаблоны

Вызов подтверждается через импорты вызывающего файла: ``f()`` — если ``f`` импортирован
из модуля-определителя; ``mod.f()`` / ``dc.f()`` — если ``mod`` указывает на этот модуль
или на пакет-фасад над ним; учитываются относительные импорты и ``from M import *``.
Остальное (``obj.save()`` у неизвестного объекта, частые имена) помечается ``?`` — проверь вручную.
"""
import ast
import os
import re
from collections import defaultdict

from django.conf import settings
from django.core.management.base import BaseCommand
from django.urls import URLPattern, URLResolver, get_resolver

ROOTS = ("blog", "tg_bot", "data_base", "ops_bot", "myproject")
SKIP_DIRS = {"migrations", "__pycache__", "static", "staticfiles"}
URL_TAG = re.compile(r"""{%\s*url\s+['"]([\w:.-]+)['"]""")


def _rel(path):
    return os.path.relpath(path, settings.BASE_DIR).replace(os.sep, "/")


def _dotted(expr):
    """`a.b.c` → 'a.b.c'; что-то сложнее (вызов, индекс) → ''."""
    parts = []
    while isinstance(expr, ast.Attribute):
        parts.append(expr.attr)
        expr = expr.value
    if isinstance(expr, ast.Name):
        return ".".join([expr.id, *reversed(parts)])
    return ""


def _module_of(rel):
    mod = rel[:-3].replace("/", ".")
    return mod[: -len(".__init__")] if mod.endswith(".__init__") else mod


class _Index:
    """``sources`` — {rel: исходник} вместо обхода диска (для тестов)."""

    def __init__(self, sources=None):
        self.defs = defaultdict(list)    # name -> [(rel, line, qual, sig, doc)]
        self.calls = defaultdict(set)    # callee name -> {(rel, qual, line, receiver)}
        self.imports = defaultdict(set)  # rel -> {imported names and modules}
        self.aliases = defaultdict(dict)  # rel -> {локальное имя: полное имя модуля/символа}
        self.stars = defaultdict(list)   # rel -> [модули из `from M import *`]
        self.mod_rel = {}                # полное имя модуля -> rel
        self.templates = defaultdict(set)  # (rel, qual) -> {'x.html'}
        self.file_syms = defaultdict(list)
        self.tests = []                  # (rel, source)
        if sources is not None:
            for rel, src in sources.items():
                self._parse_source(rel, src)
            return
        base = settings.BASE_DIR
        for root in ROOTS:
            for dirpath, dirs, files in os.walk(os.path.join(base, root)):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for fn in files:
                    if fn.endswith(".py"):
                        self._parse(os.path.join(dirpath, fn))

    def _parse(self, path):
        try:
            src = open(path, encoding="utf-8").read()
        except UnicodeDecodeError:
            return
        self._parse_source(_rel(path), src)

    def _parse_source(self, rel, src):
        try:
            tree = ast.parse(src)
        except SyntaxError:
            return
        if "/tests/" in rel or os.path.basename(rel).startswith("test_"):
            self.tests.append((rel, src))
            return
        pkg = _module_of(rel) if rel.endswith("__init__.py") else _module_of(rel).rpartition(".")[0]
        self.mod_rel[_module_of(rel)] = rel
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.imports[rel].update(a.asname or a.name for a in node.names)
                for a in node.names:
                    self.aliases[rel][a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level:  # относительный импорт: от пакета текущего файла
                    base = pkg.rsplit(".", node.level - 1)[0] if node.level > 1 else pkg
                    mod = f"{base}.{mod}" if mod else base
                if mod:
                    self.imports[rel].add(mod)
                self.imports[rel].update(a.asname or a.name for a in node.names)
                for a in node.names:
                    if a.name == "*":
                        self.stars[rel].append(mod)
                    else:
                        self.aliases[rel][a.asname or a.name] = f"{mod}.{a.name}"
        self._walk(tree.body, rel, "")

    def _walk(self, body, rel, prefix):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                qual = f"{prefix}{node.name}"
                if isinstance(node, ast.ClassDef):
                    sig = "class"
                else:
                    sig = "(" + ", ".join(a.arg for a in node.args.args) + ")"
                doc = (ast.get_docstring(node) or "").strip().split("\n")[0][:90]
                self.defs[node.name].append((rel, node.lineno, qual, sig, doc))
                self.file_syms[rel].append((node.lineno, qual, sig, doc))
                if isinstance(node, ast.ClassDef):
                    self._walk(node.body, rel, qual + ".")
                else:
                    self._body(node, rel, qual)

    def _body(self, fn, rel, qual):
        for node in ast.walk(fn):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.id if isinstance(f, ast.Name) else (
                    f.attr if isinstance(f, ast.Attribute) else None)
                if name:
                    # получатель: None — голый вызов f(); 'a.b' — вызов a.b.f(); '' — неизвестный объект
                    recv = None if isinstance(f, ast.Name) else _dotted(f.value)
                    self.calls[name].add((rel, qual, node.lineno, recv))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) \
                    and node.value.endswith((".html", ".txt")) and "/" in node.value:
                self.templates[(rel, qual)].add(node.value)

    def callers(self, name, def_rel=None):
        """[(rel, qual, line, sure)]. ``sure`` — вызов разрешён через импорты к определению.

        ``def_rel`` — ограничиться определением в этом файле (если одноимённых несколько).
        """
        defs = [d for d in self.defs.get(name, []) if def_rel in (None, d[0])]
        def_mods = {_module_of(d[0]) for d in defs}
        def_files = {d[0] for d in defs}
        out = []
        for rel, qual, line, recv in sorted(self.calls.get(name, ()), key=lambda c: c[:3]):
            sure = self._resolves(rel, name, recv, def_mods, def_files)
            if def_rel and not sure and len(self.defs.get(name, [])) > 1:
                continue  # вызов явно другого одноимённого определения — не наш
            out.append((rel, qual, line, sure))
        return out

    def _aliases(self, rel, depth=0):
        """Алиасы файла + пришедшие через `from M import *` (свои важнее)."""
        out = {}
        if depth < 4:
            for mod in self.stars.get(rel, ()):
                star_rel = self.mod_rel.get(mod)
                if star_rel:
                    out.update(self._aliases(star_rel, depth + 1))
        out.update(self.aliases.get(rel, {}))
        return out

    def _resolves(self, rel, name, recv, def_mods, def_files):
        def hits(target):  # target — полное имя модуля; фасад пакета реэкспортирует подмодули
            return any(m == target or m.startswith(target + ".") for m in def_mods)

        aliases = self._aliases(rel)
        if recv is None:
            if rel in def_files:
                return True
            full = aliases.get(name)
            return bool(full) and hits(full.rpartition(".")[0])
        if recv in ("self", "cls"):
            return rel in def_files
        if not recv:
            return False
        head, _, rest = recv.partition(".")
        if head not in aliases:
            return False
        target = aliases[head] + (f".{rest}" if rest else "")
        return hits(target)


def _url_map():
    """callback 'module.func' -> [(route, name)]."""
    res = defaultdict(list)

    def walk(patterns, prefix):
        for p in patterns:
            if isinstance(p, URLResolver):
                walk(p.url_patterns, prefix + str(p.pattern))
            elif isinstance(p, URLPattern):
                cb = getattr(p.callback, "view_class", p.callback)
                key = f"{cb.__module__}.{cb.__qualname__}"
                res[key].append((prefix + str(p.pattern), p.name))
    walk(get_resolver().url_patterns, "/")
    return res


def _template_url_users(url_name):
    hits = []
    for tdir in ("blog/templates", "tg_bot/templates", "templates"):
        base = os.path.join(settings.BASE_DIR, tdir)
        for dirpath, _, files in os.walk(base):
            for fn in files:
                p = os.path.join(dirpath, fn)
                try:
                    for i, line in enumerate(open(p, encoding="utf-8"), 1):
                        if any(m == url_name for m in URL_TAG.findall(line)):
                            hits.append(f"{_rel(p)}:{i}")
                except UnicodeDecodeError:
                    pass
    return hits


class Command(BaseCommand):
    help = "Граф связей кода: --impact <имя> | --file <путь> | --url <url-name>"

    def add_arguments(self, parser):
        parser.add_argument("--impact", help="функция/класс: определения, вызывающие, URL, шаблоны, тесты")
        parser.add_argument("--depth", type=int, default=2, help="глубина цепочки вызывающих (по умолч. 2)")
        parser.add_argument("--file", help="оглавление .py-файла: символы, строки, число внешних вызывающих")
        parser.add_argument("--url", help="имя URL: маршрут, вьюха, шаблоны со ссылкой")

    def handle(self, *args, **o):
        if not (o["impact"] or o["file"] or o["url"]):
            self.stdout.write(self.help)
            return
        out = getattr(self.stdout, "_out", None)
        if hasattr(out, "reconfigure"):  # Windows-консоль cp1251 → utf-8
            out.reconfigure(encoding="utf-8", errors="replace")
        idx = _Index()
        w = self.stdout.write
        if o["file"]:
            rel = o["file"].replace("\\", "/")
            w(f"# {rel}")
            for line, qual, sig, doc in idx.file_syms.get(rel, []):
                short = qual.rsplit(".", 1)[-1]
                ext = sum(1 for c in idx.callers(short) if c[0] != rel and c[3])
                w(f"  {line:>5} {qual}{'' if sig == 'class' else sig}"
                  f"{'  [' + str(ext) + ' внеш.]' if ext else ''}{'  — ' + doc if doc else ''}")
        if o["url"]:
            self._url(idx, o["url"], w)
        if o["impact"]:
            self._impact(idx, o["impact"], o["depth"], w)

    def _impact(self, idx, name, depth, w):
        name = name.rsplit(".", 1)[-1]
        defs = idx.defs.get(name)
        if not defs:
            w(f"Символ «{name}» не найден в {', '.join(ROOTS)}.")
            return
        w(f"# {name}")
        for rel, line, qual, sig, doc in defs:
            w(f"  def {rel}:{line} {qual}{'' if sig == 'class' else sig}{'  — ' + doc if doc else ''}")
        urls = _url_map()
        w("## Вызывающие (? — не подтверждено импортом)")
        seen, affected = set(), []

        def tree(n, level):
            for rel, qual, line, sure in idx.callers(n):
                key = (rel, qual)
                mark = "" if sure else "?"
                rep = key in seen
                w(f"  {'  ' * level}{mark}{rel}:{line} {qual}{'  (уже выше)' if rep else ''}")
                if rep:
                    continue
                seen.add(key)
                if sure:
                    affected.append(key)
                if level + 1 < depth:
                    tree(qual.rsplit(".", 1)[-1], level + 1)
        tree(name, 0)
        if not seen:
            w("  — нет")
        w("## Точки входа (URL / шаблоны)")
        found = False
        for rel, qual in [(d[0], d[2]) for d in defs] + affected:
            key = f"{_module_of(rel)}.{qual}"
            for route, uname in urls.get(key, []):
                found = True
                w(f"  URL {route}  name={uname}  ← {qual}")
            for t in sorted(idx.templates.get((rel, qual), ())):
                found = True
                w(f"  tpl {t}  ← {qual}")
        if not found:
            w("  — нет прямых")
        w("## Тесты, где упоминается")
        pat = re.compile(rf"\b{re.escape(name)}\b")
        tests = [rel for rel, src in idx.tests if pat.search(src)]
        w("  " + ("\n  ".join(tests) if tests else "— нет: добавь тест (TDD)"))

    def _url(self, idx, url_name, w):
        for key, items in _url_map().items():
            for route, uname in items:
                if uname == url_name:
                    w(f"URL {route}  name={uname}  → {key}")
                    fn = key.rsplit(".", 1)[-1]
                    for rel, qual in idx.templates:
                        if qual.rsplit(".", 1)[-1] == fn:
                            for t in sorted(idx.templates[(rel, qual)]):
                                w(f"  рендерит {t}")
        hits = _template_url_users(url_name)
        w("Ссылаются в шаблонах:" + ("\n  " + "\n  ".join(hits) if hits else " — нет"))
