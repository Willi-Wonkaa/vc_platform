"""Каталог переиспользуемых компонентов: UI (data-атрибуты в шаблонах) и пулы Python.

Зачем: агент (и человек) перед тем, как писать своё, находит готовое в
``documentation/components/README.md`` («задача → компонент»). Устаревшие варианты
помечены и держатся храповиком ``DEPRECATED_BASELINE`` — новых использований нет.

Сгенерированные части (где используется, API модуля) обновляет ``manage.py docs sync``.
"""
import ast
import re
from dataclasses import dataclass
from pathlib import Path

from django.conf import settings

from .markers import merge_generated, write_if_changed

BASE = Path(settings.BASE_DIR)
DOCS = BASE / "documentation" / "components"
TEMPLATE_DIRS = ("blog/templates", "tg_bot/templates", "templates")
INCLUDE_RE = re.compile(r"""{%\s*(?:include|extends)\s+['"]([^'"]+)['"]""")


@dataclass(frozen=True)
class Component:
    title: str
    marker: str              # regex по тексту шаблона
    task: str                # «задача», для которой его брать (README)
    source: str              # где живёт поведение
    status: str = "canonical"  # canonical | deprecated
    replaced_by: str = ""


REGISTRY = {
    "chip-select": Component(
        "Выбор нескольких значений (чипы)", r"data-chip-select\b",
        "выбрать **несколько** значений из известного списка", "blog/static/blog/js/selects.js::initChipSelects"),
    "chip-single": Component(
        "Выбор одного значения чипами", r"data-chip-single\b",
        "выбрать **одно** значение из короткого списка чипами", "blog/static/blog/js/selects.js"),
    "user-picker": Component(
        "Выбор людей из всей базы", r"data-select-remote\b",
        "выбрать **людей** (поиск по всей базе на сервере)", "blog/static/blog/js/selects.js::initRemoteSelect"),
    "modal": Component(
        "Модальное окно / bottom-sheet", r"data-modal\b(?!-)",
        "открыть карточку, форму или подтверждение поверх страницы", "blog/static/blog/js/modal.js::openModal"),
    "modal-form": Component(
        "Форма в модалке", r"data-modal-form\b|_modal_form\.html",
        "отправить форму без ухода со страницы", "blog/static/blog/js/modal.js::bindModalForm"),
    "sortable-table": Component(
        "Сортируемая таблица", r"data-sortable\b",
        "список/таблица с сортировкой и скрытием колонок", "blog/static/blog/js/tables.js"),
    "table-search": Component(
        "Поиск по таблице", r"data-table-filter\b|_table_search\.html",
        "поиск по строкам таблицы (все слова, ё/е, без регистра)", "blog/static/blog/js/tables.js::initTableFilter"),
    "infinite-scroll": Component(
        "Подгрузка таблицы порциями", r"data-infinite-scroll\b",
        "длинный список с «Показать ещё» / «Подгрузить всё»", "blog/static/blog/js/tables.js::initInfiniteScroll"),
    "datepicker": Component(
        "Выбор даты", r"data-datepicker\b",
        "ввести одну дату", "blog/static/blog/js/calendar.js"),
    "date-range": Component(
        "Диапазон дат", r"data-range-pair\b",
        "ввести период «с — по»", "blog/static/blog/js/calendar.js"),
    "timepicker": Component(
        "Выбор времени", r"data-timepicker\b",
        "ввести время", "blog/static/blog/js/calendar.js"),
    "confirm": Component(
        "Подтверждение действия", r"data-confirm\b",
        "спросить «точно?» перед опасным действием", "blog/static/blog/js/misc.js"),
    "copy-text": Component(
        "Копирование в буфер", r"data-copy-text\b",
        "скопировать ссылку/текст по кнопке", "blog/static/blog/js/misc.js"),
    "qr-scanner": Component(
        "QR-сканер", r"data-qr-scanner\b",
        "сканировать QR камерой или фото", "blog/static/blog/js/qr-scanner.js::initQrScanner"),
    "shift-chips": Component(
        "Ввод списка смен чипами", r"data-shift-chips-json\b",
        "собрать в форме список **новых смен** (дата, время, сколько нужно)",
        "blog/static/blog/js/forms.js::initShiftChips"),
    # --- устаревшие: новое использование запрещено храповиком -----------------
    "select-multiple": Component(
        "Голый <select multiple>", r"<select\b[^>]*\bmultiple\b",
        "", "браузер", status="deprecated", replaced_by="chip-select"),
}

# Храповик: число шаблонов с устаревшим компонентом. Только уменьшать.
DEPRECATED_BASELINE = {}

_COMPILED = {slug: re.compile(c.marker, re.I) for slug, c in REGISTRY.items()}
_COMMENTS = re.compile(r"{%\s*comment\s*%}.*?{%\s*endcomment\s*%}|{#.*?#}|<!--.*?-->", re.S)
_SELECT_MULTI = re.compile(r"<select\b[^>]*\bmultiple\b[^>]*>", re.I)
_ID = re.compile(r"""\bid=["']([^"']+)["']""")
_CHIP_SOURCE = re.compile(r"""data-chip-select=["']([^"']+)["']""")


def _bare_select_multiple(html):
    """<select multiple>, видимый пользователю и не служащий источником chip-select."""
    sources = set(_CHIP_SOURCE.findall(html))
    for tag in _SELECT_MULTI.findall(html):
        if re.search(r"\bhidden\b", tag):
            continue
        m = _ID.search(tag)
        if m and m.group(1) in sources:
            continue
        return True
    return False


def detect(html):
    html = _COMMENTS.sub("", html)
    found = {slug for slug, rx in _COMPILED.items() if slug != "select-multiple" and rx.search(html)}
    if _bare_select_multiple(html):
        found.add("select-multiple")
    return found


def read_template(name):
    for d in TEMPLATE_DIRS:
        p = BASE / d / name
        if p.exists():
            return p.read_text(encoding="utf-8")
    return None


def iter_templates():
    for d in TEMPLATE_DIRS:
        root = BASE / d
        for p in sorted(root.rglob("*.html")) if root.exists() else ():
            yield p.relative_to(root).as_posix(), p.read_text(encoding="utf-8")


def template_closure(name, read=read_template, skip=("blog/base.html",)):
    """Шаблон + все включаемые/расширяемые (без общего каркаса), в порядке обхода."""
    seen, order, stack = set(), [], [name]
    while stack:
        cur = stack.pop(0)
        if cur in seen or cur in skip:
            continue
        seen.add(cur)
        src = read(cur)
        if src is None:
            continue
        order.append(cur)
        stack.extend(INCLUDE_RE.findall(src))
    return order


def usage():
    """slug → [шаблоны, где компонент встречается напрямую]."""
    out = {slug: [] for slug in REGISTRY}
    for name, src in iter_templates():
        for slug in detect(src):
            out[slug].append(name)
    return out


def deprecated_usage():
    return {slug: len(tpls) for slug, tpls in usage().items()
            if REGISTRY[slug].status == "deprecated" and tpls}


# ---------------------------------------------------------------- генерация

def _ui_block(slug, comp, tpls):
    lines = [f"| | |", "|---|---|",
             f"| Статус | {'✅ канонический' if comp.status == 'canonical' else f'⛔ устаревший → [{comp.replaced_by}]({comp.replaced_by}.md)'} |",
             f"| Когда брать | {comp.task or '— не использовать в новом коде'} |",
             f"| Поведение | `{comp.source}` |",
             f"| Признак в шаблоне | `{comp.marker}` |", "",
             f"**Где используется** ({len(tpls)}):", ""]
    lines += [f"- `{t}`" for t in tpls] or ["- нигде"]
    return "\n".join(lines)


UI_SKELETON = """# {title}

## Что это и как выглядит

## Как подключить (разметка)

## Когда НЕ использовать

## Подводные камни
"""

PY_SKELETON = """# `{module}`

## Когда использовать

## Заметки
"""


def _py_modules():
    for pkg in ("blog/services", "data_base/data_controller"):
        for p in sorted((BASE / pkg).glob("*.py")):
            if p.name != "__init__.py" and not p.name.startswith("_"):
                yield pkg, p


def _py_block(pkg, path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    mod_doc = (ast.get_docstring(tree) or "").strip().split("\n\n")[0].replace("\n", " ")
    lines = [f"Файл: `{pkg}/{path.name}`", ""]
    if mod_doc:
        lines += [f"> {mod_doc}", ""]
    rows = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
                and not node.name.startswith("_"):
            sig = "" if isinstance(node, ast.ClassDef) else \
                "(" + ", ".join(a.arg for a in node.args.args) + ")"
            doc = (ast.get_docstring(node) or "").strip().split("\n")[0].replace("|", "\\|")
            rows.append(f"| `{node.name}{sig}` | {node.lineno} | {doc} |")
    if rows:
        lines += ["| Публичное имя | Строка | Описание |", "|---|---|---|", *rows]
    else:
        lines.append("Публичных функций нет.")
    return "\n".join(lines)


def _readme_block(use):
    lines = ["## Задача → компонент (UI)", "",
             "| Задача | Компонент | Использований |", "|---|---|---|"]
    for slug, c in REGISTRY.items():
        if c.status == "canonical":
            lines.append(f"| {c.task} | [{c.title}](ui/{slug}.md) | {len(use[slug])} |")
    lines += ["", "## ⛔ Устаревшее — в новом коде не использовать", "",
              "| Вариант | Чем заменить | Осталось мест |", "|---|---|---|"]
    for slug, c in REGISTRY.items():
        if c.status == "deprecated":
            lines.append(f"| [{c.title}](ui/{slug}.md) | [{REGISTRY[c.replaced_by].title}](ui/{c.replaced_by}.md) "
                         f"| {len(use[slug])} |")
    lines += ["", "## Пулы Python (сервисы и контроллер данных)", "",
              "| Модуль | Назначение |", "|---|---|"]
    for pkg, p in _py_modules():
        doc = (ast.get_docstring(ast.parse(p.read_text(encoding="utf-8"))) or "").strip()
        first = doc.split("\n")[0].replace("|", "\\|")[:140]
        lines.append(f"| [`{pkg.split('/')[-1]}.{p.stem}`](py/{pkg.split('/')[-1]}.{p.stem}.md) | {first} |")
    return "\n".join(lines)


README_SKELETON = """# Каталог компонентов

Прежде чем писать новый виджет, функцию выборки или сервис — найди готовое здесь.
Таблицы ниже генерирует `manage.py docs sync`; описания — в файлах компонентов.
"""


def sync(dry_run=False):
    """Обновить сгенерированные блоки каталога. Возвращает список изменённых файлов."""
    changed = []
    use = usage()
    for slug, comp in REGISTRY.items():
        path = DOCS / "ui" / f"{slug}.md"
        text = path.read_text(encoding="utf-8") if path.exists() else UI_SKELETON.format(title=comp.title)
        write_if_changed(path, merge_generated(text, _ui_block(slug, comp, use[slug])), dry_run, changed)
    for pkg, p in _py_modules():
        mod = f"{pkg.split('/')[-1]}.{p.stem}"
        path = DOCS / "py" / f"{mod}.md"
        text = path.read_text(encoding="utf-8") if path.exists() else PY_SKELETON.format(module=mod)
        write_if_changed(path, merge_generated(text, _py_block(pkg, p)), dry_run, changed)
    path = DOCS / "README.md"
    text = path.read_text(encoding="utf-8") if path.exists() else README_SKELETON
    write_if_changed(path, merge_generated(text, _readme_block(use)), dry_run, changed)
    return changed
