# `services.health_alerts`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/health_alerts.py`

> REQ-ADM-006: доставка красных оповещений хелсчека в технический бот.

| Публичное имя | Строка | Описание |
|---|---|---|
| `deliver(text, payload)` | 86 | Отправить оповещение: сначала через прод, иначе напрямую в Telegram. True — доставлено. |
| `ingest_allowed(secret)` | 96 |  |
| `ingest(data)` | 101 | Записать принятое оповещение в очередь техбота (тема «health»). |
<!-- generated:end -->

## Когда использовать

## Заметки
