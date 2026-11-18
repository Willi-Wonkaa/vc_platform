# `services.bot_checkin`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/bot_checkin.py`

> Отметка на смене через бота: запросы волонтёров и перекличка тим-лидера.

| Публичное имя | Строка | Описание |
|---|---|---|
| `checkin_target(user, now)` | 71 | Смена и следующий шаг для «Отметиться»: {'shift', 'kind'} или {'error', ...}. |
| `checkin_recipients(shift, exclude)` | 108 | ТЛ позиции + штаб этого дня (без выключивших запросы), только с Telegram. |
| `request_card(request)` | 119 | Данные для сообщения подтверждающим: ФИО, футболка, позиция, время смены. |
| `request_checkin(user, now)` | 133 | Создать запрос: {'request', 'recipients', 'card'} или {'error', ...} из checkin_target. |
| `can_decide(operator, shift)` | 146 |  |
| `decide(request_id, operator, approve)` | 153 | Подтвердить/отклонить. Повторное решение не меняет первое (вернёт запрос как есть). |
| `set_muted(user, muted)` | 185 |  |
| `close_satisfied_requests()` | 190 | Ждущие запросы, уже выполненные иначе (сайт, QR, перекличка), закрываются. |
| `checkin_sync_plan()` | 200 | Решённые запросы, чьи сообщения у получателей ещё не переписаны. |
| `roll_call_shifts(operator, now)` | 210 | Смены сегодня (и идущие) на позициях, где operator — тим-лидер. |
| `start_roll_call(operator, shift_id, chat_id)` | 218 |  |
| `roll_call_view(roll_call)` | 231 | {'stats', 'pending': [...], 'marked': [...]} — каждое по алфавиту. |
| `roll_call_mark(operator, entry_id, status)` | 246 |  |
| `roll_call_star(operator, entry_id)` | 258 | «Крутышка» из переклички: (теперь_стоит, имя, статус). |
| `starred_user_ids(roll_call)` | 267 |  |
| `roll_call_changes(roll_call)` | 271 | Строки, у которых показанный в чате статус разошёлся с реальным. |
| `active_roll_calls()` | 282 | Открытые переклички сегодняшних смен — их подтягивает цикл бота. |
<!-- generated:end -->

## Когда использовать

## Заметки
