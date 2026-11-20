# `data_base/data_controller/` — единый слой доступа к данным

Единственная «прямая» точка входа к БД для бота и веб-аутентификации. Исторически был
одним файлом `data_controller.py`; теперь — пакет по доменам, но **публичный контракт
сохранён**: весь код по-прежнему делает `from data_base.data_controller import <функция>`
— имена реэкспортируются в [`__init__.py`](__init__.py).

## Что где лежит

| Модуль | Домен |
|---|---|
| [`appearance.py`](appearance.py) | `save_user_appearance`: точечная запись проверенного выбора оформления/темы и аудит владельца. |
| [`role_invitations.py`](role_invitations.py) | Приглашения с хешами токенов, отзыв ссылок и аудит использования без дублей; `role_invitation_uses_qs` для окна пользователей/времени; выдача ролей — в сервисе. |
| [`legacy_import.py`](legacy_import.py) | CRUD отпечатков людей и источников смен, создание архивных мероприятий/позиций, одобренных заявок/участий с 0 часов и приватных комментариев. Все изменения логируются с актором. |
| [`legacy_migration.py`](legacy_migration.py) | Поэтапная миграция: файлы баз и их колонки, строки базы → аккаунты, версии ФиП, сопоставления значений, происхождение загруженных ячеек (перенос/откат), смены без времени, назначение ТЛ; пул типовых позиций; расхождения анкет. Правила — `services/legacy_migration.py`, `profile_conflicts.py`, `position_pool.py`. |
| [`hard_ban.py`](hard_ban.py) | Стоп-лист `HardBan` (REQ-ROLE-005): `hard_bans_qs`, `find_hard_bans` (по id/нику/пользователю), `hard_ban_usernames`, `hard_banned_telegram_ids`, `create/update/delete_hard_ban` (с аудитом). Нормализация и матчинг — `services/hard_ban.py`. |
| [`_base.py`](_base.py) | Логгер канала `vc.db`, `actor`, generic-функции (`get_full_table`, `create_record_generic`), карта таблиц. |
| [`users.py`](users.py) | Пользователи; роли менеджер/тим-лидер; матчинг и дозаполнение профиля из прошлых заявок. |
| [`orgs.py`](orgs.py) | Организации, организаторы, их связи и взаимодействия, локации. |
| [`events.py`](events.py) | Мероприятия, смены, категории, staff, публикация, рассылка. |
| [`event_groups.py`](event_groups.py) | Новый верхний уровень мероприятий: queryset, сохранение названия и менеджеров. Прежние `events.py`/`Event` относятся к позициям. |
| [`application_pool.py`](application_pool.py) | Пул заявок на мероприятие: `pool_requests_qs`, `pool_days_qs`, сохранение/отмена заявки, отметка «забрал» (`mark_pool_day_taken`/`release_pool_day`). Правила и ACL — `services/application_pool.py`. |
| [`volunteer_wishes.py`](volunteer_wishes.py) | Табличка желающих: `volunteer_wishes_qs`, создание/правка/удаление строк, отметка «забрал» (`set_volunteer_wish_taken`). Разбор и ACL — `services/volunteer_wishes.py`. |
| [`event_sheets.py`](event_sheets.py) | CRUD направлений FaP, источника/снимка плана, исходных дней и смен, отдельных ответственных за зоны, привязок ТЛ и зашифрованного ключа Google. |
| [`qr_attendance.py`](qr_attendance.py) | Личные QR, доступ, входы/выходы; `save_shift_attendance` меняет и очищает времена, `save_qr_participation` сохраняет явку/часы. `shift_meals_qs`/`event_badges_qs`, идемпотентная выдача и `revoke_shift_meal`/`revoke_event_badge` для снятия. Изменения логируются; время передаёт сервис из подписанного сканирования, токены в лог не пишутся. |
| [`applications.py`](applications.py) | Заявки, привязка смен, участия (явка), запросы фидбека. |
| [`requirements.py`](requirements.py) | Требования меро, их привязка, исключения по пользователям. |
| [`reference.py`](reference.py) | Фидбек, комментарии, история чарна, сезоны, константы. |
| [`achievements.py`](achievements.py) | Система достижений: справочник, выданные, агрегат-кэш держателей. |
| [`reminders.py`](reminders.py) | Напоминания о сменах (`ShiftReminder`: одобренные решения по стартующим сменам, отметки «отправлено/пропущено») и согласия на обработку ПД (`UserConsent`). Правила — `blog/services/shift_reminders.py`, `blog/services/consents.py`. |
| [`bot_queue.py`](bot_queue.py) | Транспорт бота: `bot_outbox` (создание с типом/сроком `send_after`/кнопками оценки, выборка наступивших, `outbox_items` для очереди техадмина, `set_outbox_send_after`, `cancel_outbox`) и отложенное снятие кнопок. Правила очереди — `blog/services/notification_queue.py`. |
| [`querysets.py`](querysets.py) | Ленивые `*_qs()` для отчётов + скаляры (`get_current_season`). |
| [`__init__.py`](__init__.py) | Фасад: реэкспорт всего публичного `__all__`. |

## Правила (как писать код здесь)

- **Только тонкий CRUD и простые фильтры.** Бизнес-логика (ACL, пересчёты, матчинг
  сложнее «найти по полю») — в `blog/services/*`, не тут (coding-principles §1).
- **Каждая ИЗМЕНЯЮЩАЯ функция логируется** в канал `vc.db` (→ `logs/db.log`): `INSERT`/
  `UPDATE`, с `actor` (кто) и субъектом (над кем). Чтения (`get_*`) не логируем.
- **Именование:** `create_* / get_* / update_* / mark_* / add_*` возвращают объект или
  `list`; `*_qs()` — **ленивый** queryset для композиции в отчётах (не материализуй его
  тут `.list()`-ом).
- **Новую операцию доступа к данным добавляй сюда как функцию**, в подходящий доменный
  модуль, и добавь её имя в `__all__` внутри `__init__.py` (иначе она не реэкспортится).
- Модели импортируем из `blog.models`; общий логгер — из `._base`.

См. также [documentation/agent-workflow.md §5](../../documentation/agent-workflow.md),
[coding-principles.md §1](../../documentation/coding-principles.md),
[logging.md](../../documentation/logging.md).
