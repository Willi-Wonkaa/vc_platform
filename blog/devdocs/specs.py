"""Спецификации (SDD): требования ``REQ-<ДОМЕН>-<NNN>`` в ``documentation/specs/*.md``.

Формат требования в спеке::

    ## REQ-APP-012: Короткое название
    Статус: черновик | в работе | реализовано

    Когда <условие>, система должна <поведение>. (+ уточнения, примеры)

Тест ссылается на требование, упоминая его ID в docstring или комментарии.
Правила (проверяет ``blog.tests.test_devdocs_specs``): ID уникален; тест не ссылается
на несуществующее требование; «реализовано» — только при наличии теста.
Сводная таблица трассировки — в ``documentation/specs/README.md`` (``manage.py docs sync``).
"""
import re
from pathlib import Path

from django.conf import settings

from .markers import merge_generated, write_if_changed

BASE = Path(settings.BASE_DIR)
SPECS = BASE / "documentation" / "specs"
TESTS = BASE / "blog" / "tests"
REQ_HEAD = re.compile(r"^##\s+(REQ-[A-Z]+-\d{3}):\s*(.+?)\s*$", re.M)
STATUS = re.compile(r"^Статус:\s*(\S.*?)\s*$", re.M)
REQ_REF = re.compile(r"\bREQ-[A-Z]+-\d{3}\b")
STATUSES = ("черновик", "в работе", "реализовано")


def parse(text, rel):
    out = []
    heads = list(REQ_HEAD.finditer(text))
    for i, m in enumerate(heads):
        body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        st = STATUS.search(body)
        out.append({"id": m.group(1), "title": m.group(2), "file": rel,
                    "status": st.group(1).lower() if st else ""})
    return out


def all_requirements():
    reqs = []
    for p in sorted(SPECS.glob("*.md")):
        if p.name != "README.md":
            reqs += parse(p.read_text(encoding="utf-8"), p.relative_to(BASE).as_posix())
    return reqs


def test_references():
    """REQ-ID → [файлы тестов, где он упомянут]."""
    refs = {}
    for p in sorted(TESTS.rglob("*.py")):
        if p.name == "test_devdocs_specs.py":  # примеры формата внутри теста самой системы
            continue
        rel = p.relative_to(BASE).as_posix()
        for rid in sorted(set(REQ_REF.findall(p.read_text(encoding="utf-8")))):
            refs.setdefault(rid, []).append(rel)
    return refs


def problems(reqs, refs):
    out, seen = [], {}
    for r in reqs:
        if r["id"] in seen:
            out.append(f"{r['id']}: дубль ID ({seen[r['id']]} и {r['file']})")
        seen.setdefault(r["id"], r["file"])
        if r["status"] not in STATUSES:
            out.append(f"{r['id']}: статус «{r['status']}» не из {STATUSES} ({r['file']})")
        if r["status"] == "реализовано" and r["id"] not in refs:
            out.append(f"{r['id']}: «реализовано», но ни один тест на него не ссылается ({r['file']})")
    for rid, files in sorted(refs.items()):
        if rid not in seen:
            out.append(f"{rid}: на него ссылается {', '.join(files)}, но в documentation/specs его нет")
    return out


def sync(dry_run=False):
    reqs, refs = all_requirements(), test_references()
    lines = [f"Требований: **{len(reqs)}** · реализовано: **{sum(r['status'] == 'реализовано' for r in reqs)}** · "
             f"без тестов: **{sum(r['id'] not in refs for r in reqs)}**.", ""]
    if reqs:
        lines += ["| Требование | Статус | Спека | Тесты |", "|---|---|---|---|"]
        for r in reqs:
            tests = "<br>".join(f"`{t}`" for t in refs.get(r["id"], [])) or "—"
            lines.append(f"| `{r['id']}` {r['title']} | {r['status']} | [{Path(r['file']).name}]({Path(r['file']).name}) | {tests} |")
    changed = []
    path = SPECS / "README.md"
    if path.exists():
        write_if_changed(path, merge_generated(path.read_text(encoding="utf-8"), "\n".join(lines)), dry_run, changed)
    return changed
