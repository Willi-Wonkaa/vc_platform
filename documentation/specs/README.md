# Спецификации (SDD): требования → тесты → код

Новая функциональность и изменение поведения идут по цепочке:

1. **Требование** — в спеке домена `documentation/specs/<домен>.md` (`applications.md`,
   `events.md`, `roles.md`, `bot.md`, `notifications.md`…), со статусом `черновик`.
   Если требование меняет существующее поведение — правится старый `REQ`, новый не заводится.
2. **Тест** по требованию — его ID в docstring теста (TDD, agent-workflow §5а). Статус → `в работе`.
3. **Код**, пока тест не станет зелёным.
4. **Статус → `реализовано`**, затем `python manage.py docs sync` (обновит таблицу ниже).
   Если поменялись экраны, доступ или пути — обнови и их (docs-system.md).

Спеки описывают **текущее** поведение системы. Старые домены не переписываем разом:
спека домена появляется, когда в нём начинается новая работа.

## Формат

```markdown
# Заявки

## REQ-APP-001: Подача только с заполненным профилем
Статус: реализовано

Когда у волонтёра не заполнены ФИО, Telegram или телефон, система не принимает заявку
и предлагает заполнить профиль, вернув его после заполнения к подаче.

- Пример: …
- Не входит: …
```

- ID: `REQ-<ДОМЕН>-<NNN>`, домен — латиницей заглавными (`APP`, `EVT`, `ROLE`, `BOT`, `NTF`…),
  номер — три цифры, по порядку внутри домена; удалённые номера не переиспользуются.
- Статус: `черновик` | `в работе` | `реализовано`.
- Формулировка: «Когда <условие>, система должна <поведение>» — проверяемо, без реализации.

Тест ссылается так:

```python
def test_incomplete_profile_cannot_apply(self):
    """REQ-APP-001: без телефона заявку не принять — ведём на заполнение профиля."""
```

## Что проверяется автоматически

`blog.tests.test_devdocs_specs`: ID уникальны; статус из списка; `реализовано` — только если
на требование ссылается хотя бы один тест; тест не ссылается на несуществующее требование.

## Трассировка

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Требований: **39** · реализовано: **39** · без тестов: **0**.

| Требование | Статус | Спека | Тесты |
|---|---|---|---|
| `REQ-ADM-001` Вход под пользователем | реализовано | [admin.md](admin.md) | `blog/tests/test_tech_special.py`<br>`blog/tests/test_user_presence.py` |
| `REQ-ADM-002` Пометка действий в логах | реализовано | [admin.md](admin.md) | `blog/tests/test_tech_special.py` |
| `REQ-ADM-003` Мониторинг портов прода с тестового стенда | реализовано | [admin.md](admin.md) | `blog/tests/test_port_health.py` |
| `REQ-ADM-004` Очередь оповещений | реализовано | [admin.md](admin.md) | `blog/tests/test_notification_queue.py` |
| `REQ-ADM-005` Оповещения пользователям в техническом боте | реализовано | [admin.md](admin.md) | `blog/tests/test_ops_notifications.py` |
| `REQ-ADM-006` Глубокий хелсчек от имени тестового пользователя и красные оповещения в техбот | реализовано | [admin.md](admin.md) | `blog/tests/test_health_deep.py` |
| `REQ-APP-001` «Принять всех» — только POST | реализовано | [applications.md](applications.md) | `blog/tests/test_application_flows.py` |
| `REQ-APP-002` Подача заявки без подтверждения Telegram — достаточно одного способа связи | реализовано | [applications.md](applications.md) | `blog/tests/test_application_flows.py`<br>`blog/tests/test_bot_applications.py`<br>`blog/tests/test_pool_visibility.py` |
| `REQ-APP-003` Подача заявки в пул мероприятия | реализовано | [applications.md](applications.md) | `blog/tests/test_application_pool.py` |
| `REQ-APP-004` Таблица пула и «Забрать» | реализовано | [applications.md](applications.md) | `blog/tests/test_application_pool.py`<br>`blog/tests/test_pool_visibility.py` |
| `REQ-APP-005` Заявки из пула видны на страницах «Заявки» и мероприятия | реализовано | [applications.md](applications.md) | `blog/tests/test_pool_visibility.py` |
| `REQ-BOT-001` Отбивка при ошибке | реализовано | [bot.md](bot.md) | `blog/tests/test_bot_error_replies.py` |
| `REQ-BOT-002` QR, если фото не отправилось | реализовано | [bot.md](bot.md) | `blog/tests/test_bot_error_replies.py` |
| `REQ-BOT-003` QR загружается в Telegram один раз | реализовано | [bot.md](bot.md) | `blog/tests/test_bot_error_replies.py` |
| `REQ-BOT-004` «Изменить пароль» в боте с отменой | реализовано | [bot.md](bot.md) | `blog/tests/test_bot_webaccess.py` |
| `REQ-BOT-005` Mini App в боте не показывается | реализовано | [bot.md](bot.md) | `blog/tests/test_settings_and_letters_misc.py`<br>`blog/tests/test_webapp_menu_button.py` |
| `REQ-BOT-006` /events — мероприятия и дни, подача в пул | реализовано | [bot.md](bot.md) | `blog/tests/test_application_pool.py`<br>`blog/tests/test_pool_visibility.py` |
| `REQ-BOT-007` /myapps — основная информация по принятой заявке | реализовано | [bot.md](bot.md) | `blog/tests/test_bot_myapps_info.py` |
| `REQ-EVT-001` Эмодзи у функций — только в списке формы позиции | реализовано | [events.md](events.md) | `blog/tests/test_function_emoji.py` |
| `REQ-EVT-002` «Закрыть набор на всё мероприятие» | реализовано | [events.md](events.md) | `blog/tests/test_event_group_close.py` |
| `REQ-EVT-003` «Закрыть всё мероприятие» | реализовано | [events.md](events.md) | `blog/tests/test_event_group_close.py` |
| `REQ-EVT-004` Несколько приёмов пищи в смене | реализовано | [events.md](events.md) | `blog/tests/test_meal_slots.py` |
| `REQ-EVT-005` Аналитика на странице функции | реализовано | [events.md](events.md) | `blog/tests/test_meal_slots.py` |
| `REQ-EVT-006` Дашборд дня мероприятия | реализовано | [events.md](events.md) | `blog/tests/test_event_day_dashboard.py`<br>`blog/tests/test_pie_chart.py` |
| `REQ-EVT-007` Общий список волонтёров мероприятия | реализовано | [events.md](events.md) | `blog/tests/test_event_day_dashboard.py` |
| `REQ-NTF-001` «Часы на Добро.ру выставлены» | реализовано | [notifications.md](notifications.md) | `blog/tests/test_dobro_hours_notice.py` |
| `REQ-ROLE-001` Временный тимлид | реализовано | [roles.md](roles.md) | `blog/tests/test_roles_v2.py`<br>`blog/tests/test_user_table.py` |
| `REQ-ROLE-002` Штаб на день мероприятия | реализовано | [roles.md](roles.md) | `blog/tests/test_hq_by_function.py`<br>`blog/tests/test_roles_v2.py` |
| `REQ-ROLE-003` Назначение временного тимлида в настройках | реализовано | [roles.md](roles.md) | `blog/tests/test_roles_v2.py` |
| `REQ-ROLE-004` Штаб по функции | реализовано | [roles.md](roles.md) | `blog/tests/test_hq_by_function.py` |
| `REQ-ROLE-005` Стоп-лист («не работаем с …») | реализовано | [roles.md](roles.md) | `blog/tests/test_hard_ban.py` |
| `REQ-STAT-001` Мероприятия и смены — раздельно | реализовано | [stats.md](stats.md) | `blog/tests/test_event_and_shift_counts.py` |
| `REQ-ACH-001` Достижения считают забеги, а не позиции | реализовано | [stats.md](stats.md) | `blog/tests/test_achievement_race_counts.py` |
| `REQ-ACH-002` Одно число достижений везде | реализовано | [stats.md](stats.md) | `blog/tests/test_achievement_earned_count.py` |
| `REQ-STAT-002` Граф пользовательских путей в технической аналитике | реализовано | [stats.md](stats.md) | `blog/tests/test_journey_graph.py` |
| `REQ-STAT-003` Порог разрыва сессии выбирается в графе путей | реализовано | [stats.md](stats.md) | `blog/tests/test_journey_graph.py` |
| `REQ-TL-001` Сводка о волонтёре для решения по заявке | реализовано | [team-leader.md](team-leader.md) | `blog/tests/test_volunteer_card.py` |
| `REQ-UI-001` Ник в Telegram — `@ник` и ссылка в чат | реализовано | [ui.md](ui.md) | `blog/tests/test_tg_username_display.py` |
| `REQ-UI-002` Иконки «был на сайте / начинал диалог с ботом» у имени в профиле | реализовано | [ui.md](ui.md) | `blog/tests/test_user_presence.py` |
<!-- generated:end -->
