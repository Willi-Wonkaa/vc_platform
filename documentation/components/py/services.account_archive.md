# `services.account_archive`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/account_archive.py`

> Удаление аккаунта тех. админом — через архив на 30 дней (решение 2026-11-13).

| Публичное имя | Строка | Описание |
|---|---|---|
| `archive_account(operator, user, reason)` | 28 |  |
| `restore_account(operator, archive_id)` | 39 |  |
| `archived_accounts()` | 54 |  |
| `purge_expired(now)` | 58 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
