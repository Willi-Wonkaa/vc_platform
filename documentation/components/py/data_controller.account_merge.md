# `data_controller.account_merge`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/account_merge.py`

> Доступ к данным: объединение аккаунтов (веб-регистрация → старый профиль).

| Публичное имя | Строка | Описание |
|---|---|---|
| `clean_telegram_username(value)` | 14 |  |
| `user_history_size(user)` | 21 | Сколько истории у аккаунта: участия + заявки (кого считать основным при слиянии). |
| `users_by_telegram_username(username, exclude_user_id)` | 27 | Аккаунты с таким Telegram-username (без учёта регистра и «@»). |
| `fold_record(keep, duplicate, operator)` | 69 | Дубль-запись (после слияния аккаунтов у человека две одинаковые) сливается в |
| `merge_user_into(source, target, values, operator)` | 79 | Перенести связи source → target, записать в target поля `values`, удалить source. |
<!-- generated:end -->

## Когда использовать

## Заметки
