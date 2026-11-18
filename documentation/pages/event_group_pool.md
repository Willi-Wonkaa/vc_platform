# Пул заявок мероприятия

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_pool` → `/events/groups/<int:group_id>/pool/` |
| Вьюха | `blog.views.application_pool.event_group_pool` (`blog/views/application_pool.py:82`) |
| Шаблоны | `blog/event_group_pool.html`<br>`blog/partials/_pool_table.html`<br>`blog/partials/_pool_position_pick.html` |
| Доступ | `login_required`, `can_view_pool`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `can_view_pool` ([services.application_pool](../components/py/services.application_pool.md))<br>`fmt_day_short` ([services.formatting](../components/py/services.formatting.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`pool_rows` ([services.application_pool](../components/py/services.application_pool.md))<br>`view_for_days` ([services.application_pool](../components/py/services.application_pool.md))<br>`viewer_positions` ([services.application_pool](../components/py/services.application_pool.md)) |
| Пути CJM | [CJM — Тим-лидер](../journeys/team-leader-web.html) — «Пул заявок мероприятия» |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`pending_applications`](pending_applications.md) |
| Куда ведёт | [`event_group_detail`](event_group_detail.md), `pool_return`, `pool_take`, [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

Общий пул заявок на мероприятие (REQ-APP-003/004): волонтёры отметили удобные дни, тимлиды и
менеджеры подбирают людей на свои позиции кнопкой «Забрать».

## Что видит пользователь

- Переключатель вида «По заявке» (строка на заявку, дни списком) / «По дням» (строка на каждый день), `?pool_view=request|day`.
- Фильтры: дни (chip-select), «Скрыть забранных», поиск по имени и @нику. С фильтром по дням в виде «по заявке» появляется колонка «Совпало дней».
- Колонки: ФИО, Telegram, возраст, комментарий, дни, смен и мероприятий за сезон, часы, звёзды, статус (ЧС), churn (только менеджеру), «Забрал: тимлид → позиция».

## Действия и куда они ведут

- «Забрать» (POST `pool_take`): тимлид — на свою позицию (если их несколько, выбор в списке), менеджер — на любую. В виде «по дням» — этот день, «по заявке» — все незабранные дни. Возврат на эту же страницу.
- «Вернуть в пул» (POST `pool_return`): забравший тимлид или менеджер.

## Бизнес-правила

- Доступ: менеджер, тимлид позиции этого мероприятия, временный тимлид этого мероприятия; остальные — 403.
- «Забрать» создаёт/дополняет заявку на позицию и одобряет смены позиции в выбранные дни через `process_shift_decision` (уведомление волонтёру, пересечения, участие, агрегаты). Уже забранный день забрать нельзя.
- «Вернуть в пул» убирает эти смены из заявки на позицию (`remove_shifts`).

## UX: известные проблемы и идеи

- Фильтры применяются кнопкой (серверный GET), а не на лету.
