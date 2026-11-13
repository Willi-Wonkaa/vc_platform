"""Бэкап базы (2026-11-13): кнопка «💾 Бэкап» в техботе и ежедневный в 23:55 МСК.

SQLite копируется онлайн через backup API (согласованная копия, даже пока сайт и бот
пишут), проверяется `integrity_check`, вместе с архивной БД удалённых аккаунтов
упаковывается в zip. Ежедневные хранятся BACKUP_KEEP_DAYS дней, ручные — последние 5.
"""
import sqlite3
import tempfile
import zipfile
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.utils import timezone

DAILY_AT = (23, 55)  # МСК
MANUAL_KEEP = 5


class BackupError(Exception):
    pass


def _sqlite_path(alias):
    db = settings.DATABASES.get(alias) or {}
    if 'sqlite3' not in db.get('ENGINE', ''):
        return None
    return Path(db['NAME'])


def _copy(source, target):
    src = sqlite3.connect(str(source))
    dst = sqlite3.connect(target)
    try:
        src.backup(dst)
        ok = dst.execute('pragma integrity_check').fetchone()[0]
    finally:
        dst.close()
        src.close()
    if ok != 'ok':
        raise BackupError(f'Копия {source.name} не прошла проверку целостности: {ok}')


def backup_dir(kind):
    path = Path(settings.BACKUP_DIR) / kind
    path.mkdir(parents=True, exist_ok=True)
    return path


def make_backup(kind='manual'):
    """Создать бэкап; вернуть путь к zip. kind: manual | daily."""
    main = _sqlite_path('default')
    if main is None:
        raise BackupError('Бэкап из бота умеет только SQLite (на PostgreSQL — pg_dump).')
    stamp = timezone.localtime().strftime('%Y-%m-%d_%H-%M')
    target = backup_dir(kind) / f'vc-db-{stamp}.zip'
    with tempfile.TemporaryDirectory() as tmp:
        files = [(main, 'db.sqlite3')]
        archive = _sqlite_path('archive')
        if archive is not None and archive.exists():
            files.append((archive, 'archive.sqlite3'))
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for source, name in files:
                copy = Path(tmp) / name
                _copy(source, copy)
                zf.write(copy, name)
    _rotate(kind)
    return target


def _rotate(kind):
    files = sorted(backup_dir(kind).glob('vc-db-*.zip'))
    if kind == 'manual':
        old = files[:-MANUAL_KEEP]
    else:
        border = (timezone.localtime() - timedelta(days=settings.BACKUP_KEEP_DAYS)).strftime('%Y-%m-%d')
        old = [f for f in files if f.name[6:16] < border]
    for path in old:
        path.unlink(missing_ok=True)


def daily_due(now=None):
    """Пора ли ежедневный бэкап: после 23:55 и сегодняшнего ещё нет."""
    now = timezone.localtime(now)
    if (now.hour, now.minute) < DAILY_AT:
        return False
    today = now.strftime('%Y-%m-%d')
    return not any(backup_dir('daily').glob(f'vc-db-{today}_*.zip'))


def describe(path):
    size = path.stat().st_size / 1024 / 1024
    return f'💾 Бэкап базы {path.stem[6:].replace("_", " ")} — {size:.1f} МБ (db + архив аккаунтов, проверен)'
