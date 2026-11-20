# /tech/notifications/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `tech_notifications` → `/tech/notifications/` |
| Вьюха | `blog.views.tech_special.tech_notifications` (`blog/views/tech_special.py:43`) |
| Шаблоны | `blog/tech_notifications.html` |
| Доступ | `tech_admin_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [datepicker](../components/ui/datepicker.md), [sortable-table](../components/ui/sortable-table.md), [timepicker](../components/ui/timepicker.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `kind_choices` ([services.notification_queue](../components/py/services.notification_queue.md))<br>`listing` ([services.notification_queue](../components/py/services.notification_queue.md))<br>`parse_limit` ([services.notification_queue](../components/py/services.notification_queue.md))<br>`parse_user_ids` ([services.notification_queue](../components/py/services.notification_queue.md))<br>`picker_preselect` ([services.notification_queue](../components/py/services.notification_queue.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`tech_special`](tech_special.md) |
| Куда ведёт | `tech_notifications_add`, `tech_notifications_cancel`, `tech_notifications_send`, [`tech_special`](tech_special.md) |
<!-- generated:end -->

## Зачем страница

Видеть, что, кому и когда пришлёт бот (REQ-ADM-004): и то, что уже стоит в очереди `bot_outbox`,
и то, что система отправит сама по расписанию. Отправить нужное сразу, добавить своё сообщение к
сроку, отменить ожидающее.

## Что видит пользователь

- Фильтры: «Кому» (user-picker, несколько человек), тип оповещения, флажок «История за 7 дней»
  (отправленные / ошибки / отменённые).
- Таблица (сортировка по времени; по клику — по человеку, типу, статусу): когда придёт (МСК), кому,
  тип, текст (обрезан до 80 символов «…….», полный — во всплывающей подсказке), когда поставлено в
  очередь («по расписанию» для запланированных), статус (в очереди / запланировано / отправлено /
  ошибка / отменено), источник.
- По умолчанию — ближайшие 50; «Показать ещё» добавляет 50.
- Форма «Добавить в очередь»: получатели (user-picker), текст, дата и время (по умолчанию — сейчас).

## Действия и куда они ведут

- «Отправить сейчас» (POST `tech_notifications_send`): запись очереди — срок «сейчас»;
  запланированное — сразу в очередь + отметка планировщика, повторно по расписанию не уйдёт.
- «Отменить» (POST `tech_notifications_cancel`) — только ожидающая запись очереди.
- «Добавить в очередь» (POST `tech_notifications_add`) — по записи на каждого получателя с Telegram.
- Все действия возвращают на эту же страницу с сообщением.
- «Спец. возможности» → [спец. возможности](tech_special.md).

## Бизнес-правила

- Только техадмин, остальным — 403.
- Прогноз (на 14 дней) строят сами планировщики теми же правилами, ничего не записывая:
  напоминания о сменах (`shift_reminders.planned`), запросы оценки — тем, кто уже отмечен «был»
  (`planned_feedback_requests`, конец смены + 3 ч), дни рождения (`birthdays.planned`: поздравление
  в 10:00, подсказка тим-лидерам). Уже наступившее показывается со временем «сейчас» — его заберёт
  ближайший цикл бота.
- Отметки «уже отправлено» при «Отправить сейчас»: `ShiftReminder`, `Participation.feedback_requested_at`,
  `BirthdayNotice`. Запрос оценки уходит через очередь с кнопками 1–10 (`bot_outbox.rating_event`).
- Срок записи очереди — `bot_outbox.send_after`; диспетчер бота берёт только наступившие.

## UX: известные проблемы и идеи

- Запрос оценки для тех, кого ещё не отметили «был», не прогнозируется — заранее неизвестно,
  придёт ли человек.
- Текст ручного сообщения уходит с HTML-разметкой Telegram: `<b>`, `<i>` работают, одиночные `<`
  лучше не использовать.
- Получатель записи очереди определяется по `chat_id`; если чат не принадлежит пользователю,
  показывается «чат <id>».
