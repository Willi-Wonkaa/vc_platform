# Таблица смен мероприятия

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_sheet` → `/events/groups/<int:group_id>/sheet/` |
| Вьюха | `blog.views.event_sheets.event_sheet` (`blog/views/event_sheets.py:8`) |
| Шаблоны | `blog/event_sheet.html`<br>`blog/partials/_sheet_help.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`event_sheet_links_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`google_sheets_connection` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`sheet_leaders_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`zone_responsibles_qs` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | [`event_group_detail`](event_group_detail.md), `event_sheet_export`, [`event_sheet_link`](event_sheet_link.md), `event_sheet_sync`, [`google_sheets_settings`](google_sheets_settings.md), [`profile_detail`](profile_detail.md), [`sheet_team_leader_bind`](sheet_team_leader_bind.md) |
<!-- generated:end -->

## Зачем страница

Связь мероприятия с таблицей смен (план FaP / Google Таблица): обмен данными и привязка тимлидов из таблицы к пользователям.

## Что видит пользователь

«Таблица смен», кнопки «Связать таблицу», «Скачать XLSX», «Настроить Google», «Открыть Google Таблицу ↗»; «Последний обмен», «Получить из Google» / «Отправить в Google». Без связи — «Таблица ещё не связана…». Блоки «Тим-лидеры из таблицы» (направление/позиция, имя в таблице, пользователь, «Привязать») и «Ответственные за зоны».

## Действия и куда они ведут

- «Связать таблицу» → [связать таблицу](event_sheet_link.md).
- «Получить из Google» → «Изменения получены из Google Таблицы.»; «Отправить в Google» → «План и оформление отправлены в Google Таблицу.» (`event_sheet_sync`).
- «Скачать XLSX» → `event_sheet_export` (файл `event-<id>-shifts.xlsx`).
- «Настроить Google» → [подключение Google](google_sheets_settings.md).
- «Привязать» → [привязка тимлида](sheet_team_leader_bind.md).

## Бизнес-правила

- Только менеджер/техадмин.
- Имена тимлидов из таблицы не объединяются с пользователями автоматически — только вручную.
- Ответственные за зоны — контакты мероприятия, прав менеджера не получают.

## UX: известные проблемы и идеи

- Ошибки обмена показываются одной строкой (первое сообщение `ValidationError`).
