# `services.notifications`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/notifications.py`

> Диспетчер уведомлений в Telegram-бота (Этап 8, architecture.md разд. 4).

| Публичное имя | Строка | Описание |
|---|---|---|
| `enqueue(chat_id, text, apply_event)` | 20 | `opts` — kind / send_after / rating_event / created_by (см. dc.create_outbox, REQ-ADM-004). |
| `notify_user(user, text, apply_event)` | 25 | Уведомление конкретному пользователю, если он приходил в бота. Если передан |
| `notify_event_staff(event, text)` | 34 | Новая заявка → тим-лидерам ИМЕННО ЭТОГО мероприятия и всем активным менеджерам, |
| `notify_application_changed(application, change_text)` | 64 | Заявка изменена повторным Excel-импортом (содержание отличается от того, что |
| `notify_application_submitted(application, unknown_age)` | 71 | Новая заявка → тим-лидерам/менеджерам. Если заявка автоматически ушла в резерв |
| `notify_application_status(application)` | 149 | Смена статуса заявки → волонтёру. При одобрении в отбивку добавляются чат каждой |
| `notify_shift_decision_status(application, shift, new_status)` | 163 | Смена статуса заявки НА КОНКРЕТНУЮ СМЕНУ → волонтёру (несколько смен одной |
| `notify_feedback_request(user, event)` | 175 | Просьба оценить мероприятие после участия (tg-bot.md §4.6). |
| `notify_became_team_leader(user)` | 180 | Пользователя назначили тим-лидером (bot-update.md §2.3.A, узел `became_tl`) — |
| `notify_assigned_to_event(user, event)` | 186 | Пользователя назначили тим-лидером НА КОНКРЕТНОЕ мероприятие (bot-update.md |
| `notify_manager_processed(application, manager)` | 195 | Заявку обработал именно менеджер (bot-update.md §2.4.A) → тим-лидерам этого меро |
| `notify_all_attended_to_managers(event, team_lead)` | 211 | «Были все» от тим-лидера (bot-update.md §2.3.D) → активным менеджерам: можно |
| `broadcast_new_event(event)` | 223 | Оповещение о мероприятии → подписанным активным волонтёрам, КРОМЕ тех, кто уже |
| `send_pending_approval_links(event)` | 253 | Досылает одобренным волонтёрам ссылки, которых у них ещё нет (общий чат меро — |
| `notify_reserve(operator, shift)` | 274 | «Сообщить резерву» (тим-лидер функции или менеджер): мягкое сообщение каждому из |
<!-- generated:end -->

## Когда использовать

## Заметки
