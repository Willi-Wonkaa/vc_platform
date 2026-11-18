# `services.notifications`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/notifications.py`

> Диспетчер уведомлений в Telegram-бота (Этап 8, architecture.md разд. 4).

| Публичное имя | Строка | Описание |
|---|---|---|
| `enqueue(chat_id, text, apply_event)` | 20 |  |
| `notify_user(user, text, apply_event)` | 24 | Уведомление конкретному пользователю, если он приходил в бота. Если передан |
| `notify_event_staff(event, text)` | 31 | Новая заявка → тим-лидерам ИМЕННО ЭТОГО мероприятия и всем активным менеджерам, |
| `notify_application_changed(application, change_text)` | 61 | Заявка изменена повторным Excel-импортом (содержание отличается от того, что |
| `notify_application_submitted(application, unknown_age)` | 68 | Новая заявка → тим-лидерам/менеджерам. Если заявка автоматически ушла в резерв |
| `notify_application_status(application)` | 139 | Смена статуса заявки → волонтёру. При одобрении в отбивку добавляются чат каждой |
| `notify_shift_decision_status(application, shift, new_status)` | 153 | Смена статуса заявки НА КОНКРЕТНУЮ СМЕНУ → волонтёру (несколько смен одной |
| `notify_feedback_request(user, event)` | 165 | Просьба оценить мероприятие после участия (tg-bot.md §4.6). |
| `notify_became_team_leader(user)` | 170 | Пользователя назначили тим-лидером (bot-update.md §2.3.A, узел `became_tl`) — |
| `notify_assigned_to_event(user, event)` | 176 | Пользователя назначили тим-лидером НА КОНКРЕТНОЕ мероприятие (bot-update.md |
| `notify_manager_processed(application, manager)` | 185 | Заявку обработал именно менеджер (bot-update.md §2.4.A) → тим-лидерам этого меро |
| `notify_all_attended_to_managers(event, team_lead)` | 201 | «Были все» от тим-лидера (bot-update.md §2.3.D) → активным менеджерам: можно |
| `broadcast_new_event(event)` | 213 | Оповещение о мероприятии → подписанным активным волонтёрам, КРОМЕ тех, кто уже |
| `send_pending_approval_links(event)` | 243 | Досылает одобренным волонтёрам ссылки, которых у них ещё нет (общий чат меро — |
| `notify_reserve(operator, shift)` | 264 | «Сообщить резерву» (тим-лидер функции или менеджер): мягкое сообщение каждому из |
<!-- generated:end -->

## Когда использовать

## Заметки
