# D:/Git/myevents — мои мероприятия (тимлид)

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `/myevents` |
| Хендлер | `cmd_myevents` (`tg_bot/handlers/team_leader.py:34`) |
| Тексты | `templates_text/common/event_title.txt`<br>`templates_text/team_leader/myevents.txt`<br>`templates_text/team_leader/myevents_empty.txt`<br>`templates_text/team_leader/myevents_line_new.txt`<br>`templates_text/team_leader/myevents_line_quiet.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | [Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Мои мероприятия»<br>[Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Нет своих меро»<br>[Бот — Тим-лидер](../journeys/team-leader-bot.html) — «Карточка мероприятия» |
<!-- generated:end -->

## Зачем

Тимлид видит свои позиции и новые заявки на них и обрабатывает их из бота.

## Что видит пользователь

«Твои мероприятия как тим-лидера» со строками по позициям (с числом новых заявок или без). Затем по каждой позиции сообщение с кнопками «📋 Все заявки», «✅ Одобрить все заявки», «📝 Явка»; если есть новые заявки — карточки заявок (кто, контакты, опыт, смены). Нет позиций — «Пока у тебя нет мероприятий, где ты тим-лидер.»

## Бизнес-правила

- Позиции — назначения `EventStaff` с ролью `team_lead`.
- Решения по заявкам и явка — с теми же правами, что на сайте (`can_process_applications`).

## UX: известные проблемы и идеи

- Нет.
