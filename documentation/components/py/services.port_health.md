# `services.port_health`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/port_health.py`

> REQ-ADM-003: мониторинг портов прода с тестового стенда.

| Публичное имя | Строка | Описание |
|---|---|---|
| `target()` | 39 |  |
| `ports()` | 43 |  |
| `probe_port(host, port, timeout)` | 105 | Одна проверка порта. Возвращает dict полей PortHealthCheck (без host/port). |
| `run_checks()` | 149 | Проверить все порты параллельно и сохранить. Без цели — ничего (прод). |
| `prune()` | 162 |  |
| `summary(now)` | 176 | По каждому порту: alive (None — проверок нет), с какого момента это состояние, аптайм за |
<!-- generated:end -->

## Когда использовать

## Заметки
