# `services.consents`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/consents.py`

> Согласие на обработку персональных данных: документ и фиксация согласия (таблица user_consents, связь по id пользователя).

| Публичное имя | Строка | Описание |
|---|---|---|
| `record_pd_consent(user, source)` | 8 | Фиксирует согласие (идемпотентно). source: web_register \| bot_start. |
<!-- generated:end -->

## Когда использовать

## Заметки
