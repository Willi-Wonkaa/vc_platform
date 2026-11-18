# `services.applications`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/applications.py`

> Обработка заявок: матчинг с профилем, approve/reject, авто-создание participations.

| Публичное имя | Строка | Описание |
|---|---|---|
| `application_shifts(application)` | 14 | Смены заявки: выбранные чипами, либо все смены меро (Excel-импорт/бот). |
| `ensure_shift_decisions(application)` | 19 | Гарантирует, что у заявки есть ApplicationShiftDecision на каждую её смену |
| `find_matching_user(telegram_username, phone, first_name, last_name)` | 48 | Матчинг заявки с профилем (db.md, бизнес-правило 5): |
| `process_application(application, new_status, processed_by)` | 58 | approve/reject заявки. При approve — авто-создание participations по сменам, |
| `remove_shifts(application, shifts, operator, note)` | 115 | Убрать смены из заявки (решение и выбор смены, участие) — «Вернуть в пул» (REQ-APP-004). |
| `process_shift_decision(application, shift, new_status, processed_by)` | 147 | approve/reject заявки ТОЛЬКО на конкретную смену — остальные смены той же |
| `application_earliest_shift(application)` | 205 | Ближайшая по времени смена заявки (выбранные чипами, либо все смены меро, |
| `can_cancel_application(application, shifts)` | 213 | Можно ли отменить заявку самим волонтёром (db.md/tg-bot.md): только пока статус |
| `application_shift_list(application)` | 235 | Смены заявки по дате (выбранные; без выбора — все смены меро). |
| `cancel_application(application, reason, shifts)` | 241 | Отмена заявки самим волонтёром — причина обязательна. Вызывающий обязан |
| `create_manual_application(event, user, created_by, shifts)` | 291 | Ручное добавление заявки волонтёра менеджером/ТЛ (пайплайн как у веб-подачи/импорта: |
| `create_volunteer_by_name(first_name, last_name, middle_name, phone, telegram_username)` | 339 | Создаёт «служебного» волонтёра по ФИО (когда менеджер вписывает человека, |
| `event_closing_checklist(event)` | 356 | Список условий для завершения мероприятия (cjm-event-lifecycle.md, этап 8). |
| `active_application_rows(user)` | 405 | Активные заявки человека на будущие смены для профиля (менеджер/тим-лидер видят, |
<!-- generated:end -->

## Когда использовать

## Заметки
