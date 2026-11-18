# `data_controller.account_archive`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/account_archive.py`

> Доступ к данным: архив удалённых аккаунтов в отдельной БД `archive`.

| Публичное имя | Строка | Описание |
|---|---|---|
| `archive_and_delete_user(user)` | 16 | Сохранить аккаунт и всё каскадно удаляемое в архив, затем удалить из основной БД. |
| `archived_accounts_qs()` | 47 |  |
| `get_archived_account(pk)` | 51 |  |
| `restore_archived_user(record, operator)` | 55 | Вернуть записи из архива в основную БД (с прежними id) и связи; удалить архив. |
| `delete_expired_archives(now)` | 68 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
