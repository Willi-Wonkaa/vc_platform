"""Документация, связанная с кодом: паспорта страниц, каталог компонентов, пути CJM.

    manage.py docs sync     # обновить сгенерированные блоки + HTML путей CJM
    manage.py docs check    # ничего не писать; код 1, если что-то устарело или CJM невалиден
    manage.py docs build    # sync + сборка портала MkDocs в documentation/_site (если установлен)

Обзор системы — documentation/docs-system.md.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from blog.devdocs import bot, components, journeys, notifications, pages, specs
from blog.devdocs.surface import url_names

JOURNEYS = Path(settings.BASE_DIR) / "documentation" / "journeys"


class Command(BaseCommand):
    help = "Документация: sync | check | build"

    def add_arguments(self, parser):
        parser.add_argument("action", choices=("sync", "check", "build"))

    def handle(self, *args, action, **o):
        out = getattr(self.stdout, "_out", None)
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")
        names = url_names()
        bot_names = bot.anchor_names()
        notify_names = {i["name"] for i in notifications.catalog()}
        bad = {f.name: journeys.validate(journeys.load(f), names, bot_names, notify_names) for f in sorted(JOURNEYS.glob("*.json"))}
        bad = {k: v for k, v in bad.items() if v}
        for f, errs in bad.items():
            for e in errs:
                self.stderr.write(f"CJM {f}: {e}")
        dry = action == "check"
        changed = (pages.sync(dry_run=dry) + components.sync(dry_run=dry) + notifications.sync(dry_run=dry) + bot.sync(dry_run=dry)
                   + specs.sync(dry_run=dry)
                   + journeys.build(JOURNEYS, dry_run=dry))
        verb = "устарело" if dry else "обновлено"
        self.stdout.write(f"{verb}: {len(changed)}")
        for c in changed[:50]:
            self.stdout.write(f"  {c}")
        if dry and (changed or bad):
            raise CommandError("документация устарела — запусти `manage.py docs sync`")
        if action == "build":
            if not shutil.which("mkdocs") and not _has_mkdocs():
                raise CommandError("mkdocs не установлен: pip install -r requirements-docs.txt")
            subprocess.run([sys.executable, "-m", "mkdocs", "build", "-q"],
                           cwd=settings.BASE_DIR, check=True)
            self.stdout.write("портал: docs_site/index.html")


def _has_mkdocs():
    try:
        import mkdocs  # noqa: F401
        return True
    except ImportError:
        return False
