# `services.formatting`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/formatting.py`

> Единые форматтеры даты/времени для отчётов, экспортов и справок.

| Публичное имя | Строка | Описание |
|---|---|---|
| `fmt_date(value)` | 21 | Дата как `dd.mm.YYYY`. Пусто/None → «—». Не-дата → str(value). |
| `fmt_dt(value, with_time)` | 32 | Дата-время как `dd.mm.YYYY HH:MM` (или только дата при `with_time=False`). |
| `fmt_time(value)` | 48 | Время `HH:MM` по Москве (TIME_ZONE): aware-datetime из БД хранится в UTC, и |
| `fmt_num(value)` | 56 | Дробное число платформы: до 2 знаков (половина — вверх), без хвостовых нулей, |
| `tg_username(value)` | 76 | Ник Telegram без `@` и ссылки: '@ivan', 't.me/ivan', ' ivan ' → 'ivan' (REQ-UI-001). |
| `tg_handle(value)` | 85 | Ник для показа: всегда с `@` ('@ivan'), пустая строка, если ника нет. |
| `fmt_day_short(value)` | 94 | Короткий день с днём недели: «21.11 (пт)» — для выбора дней в пуле заявок и в боте. |
<!-- generated:end -->

## Когда использовать

## Заметки
