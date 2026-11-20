# `services.impersonation`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/impersonation.py`

> Вход техадмина под пользователем (REQ-ADM-001, REQ-ADM-002).

| Публичное имя | Строка | Описание |
|---|---|---|
| `start(request, operator, target_id)` | 19 | Войти под пользователем `target_id`. Бросает PermissionDenied / ValidationError. |
| `stop(request)` | 43 | Вернуться в свой аккаунт. Возвращает техадмина или None (флага не было / он больше не техадмин). |
<!-- generated:end -->

## Когда использовать

## Заметки
