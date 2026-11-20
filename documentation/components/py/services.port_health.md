# `services.port_health`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/port_health.py`

> REQ-ADM-003: мониторинг портов прода с тестового стенда.

| Публичное имя | Строка | Описание |
|---|---|---|
| `target()` | 59 |  |
| `ports()` | 63 |  |
| `probe_port(host, port, timeout)` | 143 | Одна проверка порта. Возвращает dict полей PortHealthCheck (без host/port). |
| `scenario_enabled()` | 194 |  |
| `user_scenario(host, port, addr, timeout, result)` | 288 | Вход (если сессии нет или она протухла) → ЛК → мероприятия. Заполняет login_ms / cabinet_ms / |
| `alert_for(row, now)` | 340 | Оповещение по новой (ещё не сохранённой) проверке: (вид, текст) или None. Зелёные «всё ок» не шлются. |
| `run_checks()` | 382 | Проверить все порты параллельно и сохранить. Без цели — ничего (прод). |
| `prune()` | 396 |  |
| `summary(now)` | 410 | По каждому порту: alive (None — проверок нет), с какого момента это состояние, аптайм за |
<!-- generated:end -->

## Когда использовать

## Заметки
