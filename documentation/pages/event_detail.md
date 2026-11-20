# Позиция мероприятия

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_detail` → `/events/<int:event_id>/` |
| Вьюха | `blog.views.events.event_detail` (`blog/views/events.py:300`) |
| Шаблоны | `blog/event_detail.html` |
| Доступ | `login_required`, `can_process_applications`, `can_view_event_staff_data`, `can_view_position_stats`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `age_of` ([services.requirements](../components/py/services.requirements.md))<br>`application_shift_decisions_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`applications_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`can_view_event_staff_data` ([services.roles](../components/py/services.roles.md))<br>`can_view_position_stats` ([services.position_stats](../components/py/services.position_stats.md))<br>`ensure_shift_decisions` ([services.applications](../components/py/services.applications.md))<br>`event_categories_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`event_closing_checklist` ([services.applications](../components/py/services.applications.md))<br>`event_perks_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`meal_cells` ([services.handouts](../components/py/services.handouts.md))<br>`meal_slots_map` ([services.handouts](../components/py/services.handouts.md))<br>`overlap_notes` ([services.shift_overlaps](../components/py/services.shift_overlaps.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`position_handouts` ([services.handouts](../components/py/services.handouts.md))<br>`position_stats` ([services.position_stats](../components/py/services.position_stats.md))<br>`presence_stats` ([services.handouts](../components/py/services.handouts.md))<br>`requirements_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`role_options` ([services.shift_roles](../components/py/services.shift_roles.md))<br>`role_stats` ([services.shift_roles](../components/py/services.shift_roles.md))<br>`star_counts` ([services.stars](../components/py/services.stars.md))<br>`sync_team_leads` ([services.shift_roles](../components/py/services.shift_roles.md))<br>`volunteer_stars_qs` ([data_controller.stars](../components/py/data_controller.stars.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Идёт набор»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Карточка мероприятия» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_close`](event_close.md), [`event_group_dashboard`](event_group_dashboard.md), [`event_group_detail`](event_group_detail.md), [`event_group_roster`](event_group_roster.md), [`import_preview`](import_preview.md), [`legacy_migration_group`](legacy_migration_group.md), [`organization_detail`](organization_detail.md), [`organizer_detail`](organizer_detail.md), [`pending_applications`](pending_applications.md), [`profile_detail`](profile_detail.md), [`public_experience`](public_experience.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | [`application_create`](application_create.md), [`application_edit`](application_edit.md), [`application_manual_create`](application_manual_create.md), `application_shift_process`, [`event_application_process_all`](event_application_process_all.md), `event_broadcast`, `event_change_log_mark_read`, [`event_close`](event_close.md), `event_comment_add`, `event_delete`, `event_dobro_toggle`, [`event_edit`](event_edit.md), `event_feedback_add`, [`event_group_detail`](event_group_detail.md), [`event_list`](event_list.md), `event_publish`, `event_reopen`, [`event_shift_add`](event_shift_add.md), `event_shift_delete`, [`event_shift_edit`](event_shift_edit.md), [`import_preview`](import_preview.md), `participation_handout`, `participation_star`, `position_roster_export`, [`profile_detail`](profile_detail.md), `report_event_pdf`, `shift_applications_approve_all`, [`shift_chat_link`](shift_chat_link.md), `shift_decision_role`, [`shift_meal_slots`](shift_meal_slots.md), `shift_reserve_notify`, `shift_toggle_attendance_confirmed`, `shift_toggle_recruit` |
<!-- generated:end -->

## Зачем страница

Карточка позиции (`Event`) — главный рабочий экран: волонтёру — описание, смены и подача заявки;
тимлиду и менеджеру — набор по сменам, решения по заявкам, явка, выдачи и закрытие.

## Что видит пользователь

**Все вошедшие:**
- ссылка на родительское мероприятие и общую Google-таблицу (если привязана);
- описание: локация, организация, масштаб, категории, плюшки, требования, ссылка на пост;
- таблица «Смены» (дата, начало/окончание или «не указано», локация);
- кнопка «✅ Подать заявку» или «📝 Моя заявка» — если позиция опубликована, не завершена и есть
  смена, которая ещё не началась.

**Участник позиции** (подал заявку или имеет участие): блок «👥 Для участников позиции» — чат,
ссылка Добро.ру, форма оценки; блок «⭐ Отзывы о позиции».

**Тимлид чужой функции того же мероприятия** (`can_view_event_staff_data`): мини-дашборд
(тимлиды, менеджер, общий набор, набор по дням), набор по сменам — только просмотр.

**Тимлид своей позиции / менеджер** (`can_process_applications`) дополнительно:
- «Скачать Excel участников позиции»;
- лента «🔔 Изменения по заявкам» (после повторного импорта) с кнопкой «Прочитано»;
- по каждой смене: «Набор на смену: X из N», явка (пришли / не отмечены / ув. причина /
  не пришли / обед), статистика ролей, кнопки «показать резерв», оповещение резерва,
  «☐ Можно забирать» (после смены), «Принять всех на смену»;
- строки заявок: имя (ссылка на профиль), возраст, звёзды-рекомендации, пометки «⚠️ авто»
  (автоотказ), «⧉» (пересечение с другими функциями), авторезерв; кнопки ✓ «Принять» / ✗
  «В резерв»; выбор роли; явка «—/Был/Не был/Ув.»; часы; группа галочек по приёмам пищи смены (колонка «Питание») и «значок»;
- закрытие/открытие набора смены, ссылка на чат смены, кнопка «Приёмы пищи (N)» у смены
  (REQ-EVT-004: модалка со списком «Обед 1 / Обед 2 / Ужин…», по строке на приём; по умолчанию
  один «Обед»; правят менеджер и тимлид, штаб только отмечает);
- «+ Добавить волонтёров», «📥 Загрузить заявки», «Принять всех»; комментарии к позиции.

**Менеджер, тимлид позиции (в т.ч. временный) и штаб этого дня** видят карточку «Ситуация»
(REQ-EVT-005): плитки итога (набор одобрено/нужно и новые заявки, пришли, сейчас на смене,
значки, выдано по каждому приёму пищи) и полосу по каждой смене. Волонтёр и тимлиды других
позиций блок не видят. Расчёт — `services/position_stats.py`.

**Менеджер / техадмин** дополнительно в шапке: «📣 Опубликовать», «🔔 Сделать рассылку»,
«🔗 Поделиться», «Редактировать», «📄 Отчёт (DOCX)», «Завершить позицию», «🗑 Удалить»;
правка/удаление смен и «+ Добавить смену»; для завершённой — «✏️ Редактировать (явку, часы,
набор)» и блок «❤️ Часы на Добро.ру».

## Действия и куда они ведут

- «Подать заявку» → модалка [подачи заявки](application_create.md); «Моя заявка» →
  [правка заявки](application_edit.md).
- ✓/✗ у заявки → `application_shift_process` (решение по одной смене).
- «Принять всех» → [`event_application_process_all`](event_application_process_all.md);
  «Принять всех на смену» → `shift_applications_approve_all`.
- «+ Добавить волонтёров» → [ручное добавление](application_manual_create.md);
  «📥 Загрузить заявки» → [импорт](import_preview.md).
- Явка, часы, обед/значок, звезда, роль — AJAX/формы `participation_*`, `shift_decision_role`.
- «Редактировать» → [правка позиции](event_edit.md); «Завершить позицию» → [закрытие](event_close.md);
  смены → [добавить](event_shift_add.md) / [изменить](event_shift_edit.md); чат смены →
  [ссылка на чат](shift_chat_link.md).
- Ссылка на мероприятие → [страница мероприятия](event_group_detail.md).

## Бизнес-правила

- При открытии страницы набор позиции закрывается, если она прошла (`close_recruit_if_passed`).
- Смены: предстоящие по возрастанию даты, прошедшие — в конце.
- Решение по заявке хранится на каждую смену (`ApplicationShiftDecision`); принятие на одной
  смене не меняет решение на других.
- Порядок строк набора: одобренные пришедшие → одобренные не пришедшие → новые → резерв
  (резерв скрыт до «показать резерв»).
- Процент набора без потолка (перенабор виден, напр. 340%); смена с `volunteer_needed = 0` — 100%.
- Завершённая позиция (`finished`) — только просмотр; правка — через «Редактировать (явку, часы, набор)».
- Оповещение резерва уходит только по кнопке, автоматически о резерве не пишем.
  См. [каталог оповещений](../notifications.md).
- Чек-лист закрытия считается только для менеджера и незавершённой позиции; кнопка «Завершить»
  красная, когда чек-лист готов.

## UX: известные проблемы и идеи

- Вьюха не проверяет публикацию: волонтёр по прямой ссылке открывает и неопубликованную позицию
  (кнопки заявки при этом нет). ⚠ баг?
- GET-запрос страницы меняет данные (закрывает набор прошедшей позиции).
- Экран очень плотный для тимлида на телефоне: один шаблон на ~540 строк совмещает витрину,
  набор, явку и выдачи.
