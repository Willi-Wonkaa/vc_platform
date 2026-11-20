# `data_controller.port_health`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/port_health.py`

> Доступ к данным: проверки портов прода с тестового стенда (`PortHealthCheck`, REQ-ADM-003).

| Публичное имя | Строка | Описание |
|---|---|---|
| `port_checks_qs()` | 6 |  |
| `create_port_checks(rows)` | 10 | rows — список dict с полями PortHealthCheck. Технический мониторинг: без аудита по каждой строке. |
| `delete_port_checks_before(moment)` | 19 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
