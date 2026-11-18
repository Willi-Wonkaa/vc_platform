"""Сгенерированный блок внутри ручного markdown: генератор правит только его."""
import re
from pathlib import Path

from django.conf import settings

START = "<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->"
END = "<!-- generated:end -->"
_BLOCK = re.compile(r"<!-- generated:start[^>]*-->.*?<!-- generated:end -->", re.S)


def merge_generated(text, block):
    """Подставить ``block`` между маркерами; ручной текст вокруг не трогается."""
    fresh = f"{START}\n{block.strip()}\n{END}"
    if _BLOCK.search(text):
        return _BLOCK.sub(lambda _: fresh, text, count=1)
    lines = text.split("\n", 1)
    if lines[0].startswith("# "):
        rest = lines[1] if len(lines) > 1 else ""
        return f"{lines[0]}\n\n{fresh}\n{rest}"
    return f"{fresh}\n\n{text}"


def write_if_changed(path, text, dry_run, changed):
    """Записать файл, если содержимое изменилось; имя — в ``changed``."""
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old != text:
        full, base = Path(path).resolve(), Path(settings.BASE_DIR).resolve()
        changed.append(full.relative_to(base).as_posix() if full.is_relative_to(base) else str(full))
        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
