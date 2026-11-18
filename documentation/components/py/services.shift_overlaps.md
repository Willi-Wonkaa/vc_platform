# `services.shift_overlaps`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/shift_overlaps.py`

> Пересекающиеся по времени смены одного человека в разных функциях (решение 2026-11-13).

| Публичное имя | Строка | Описание |
|---|---|---|
| `overlapping_decisions(decision)` | 20 | Другие активные решения того же человека на смены, пересекающиеся по времени. |
| `reserve_overlapping_on_approve(decision, operator)` | 30 | Одобрили — пересекающиеся «на рассмотрении» уходят в резерв автоматически. |
| `release_auto_reserved(decision, operator)` | 40 | Смену сняли/отменили — вернуть то, что из-за неё ушло в резерв автоматически. |
| `user_overlapping_shifts(user, shifts)` | 45 | Для бота перед подачей: активные смены человека, пересекающиеся с выбранными. |
| `describe(decision)` | 55 |  |
| `overlap_notes(decisions)` | 64 | {id решения: «Также подал(а) на это время: …»} — пометка для тим-лидера. |
<!-- generated:end -->

## Когда использовать

## Заметки
