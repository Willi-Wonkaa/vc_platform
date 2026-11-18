# `services.backup`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/backup.py`

> Бэкап базы (2026-11-13): кнопка «💾 Бэкап» в техботе и ежедневный в 23:55 МСК.

| Публичное имя | Строка | Описание |
|---|---|---|
| `BackupError` | 20 |  |
| `backup_dir(kind)` | 44 |  |
| `make_backup(kind)` | 50 | Создать бэкап; вернуть путь к zip. kind: manual \| daily. |
| `daily_due(now)` | 82 | Пора ли ежедневный бэкап: после 23:55 и сегодняшнего ещё нет. |
| `describe(path)` | 91 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
