# Импорт заявок из Excel

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `import_preview` → `/applications/import/` |
| Вьюха | `blog.views.applications.import_preview` (`blog/views/applications.py:472`) |
| Шаблоны | `blog/import_form.html`<br>`blog/import_preview.html`<br>`blog/import_mismatch_confirm.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md) |
| Сервисы и данные | `get_event_by_id` ([data_controller.events](../components/py/data_controller.events.md))<br>`parse_excel` ([services.import_applications](../components/py/services.import_applications.md))<br>`refresh_missing_events` ([services.import_applications](../components/py/services.import_applications.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Excel-импорт»<br>[CJM — Менеджер](../journeys/manager-web.html) — «Excel-импорт» |
| Откуда ведут ссылки | [`dashboard`](dashboard.md), [`event_detail`](event_detail.md), [`pending_applications`](pending_applications.md) |
| Куда ведёт | [`event_create`](event_create.md), [`event_detail`](event_detail.md), `import_commit`, [`pending_applications`](pending_applications.md) |
<!-- generated:end -->

## Зачем страница

Загрузка заявок из Excel (например, выгрузки Google-формы): файл → превью → подтверждение.

## Что видит пользователь

1. **Форма** «Импорт заявок из Excel»: файл и кнопка «Загрузить и посмотреть превью».
2. **Расхождение** (только при входе с позиции, если в файле другие названия мероприятия):
   «Расхождение с названием мероприятия», список названий, ошибки в файле, кнопки «Всё равно
   добавить на „позиция“» и «Отмена».
3. **Превью** «Загрузка заявок из Excel»: блок «Ошибки», «Будет создано заявок: N», таблица
   «Мероприятие / ФИО / Telegram / Телефон / Профиль», для отсутствующих мероприятий — кнопки
   «+ Создать „название“», кнопка «Подтвердить импорт» и ссылка «← К мероприятию» / «← К заявкам».

## Действия и куда они ведут

- «+ Создать „…“» → модалка [новой позиции](event_create.md) с `from_import=1`; после создания
  превью пересчитывается.
- «Подтвердить импорт» → `import_commit`: «Новых заявок: N. Обновлено: M. Без изменений: K.»,
  переход на [карточку позиции](event_detail.md) (если вход с позиции) или в
  [список мероприятий](event_list.md).

## Бизнес-правила

- Доступ по измерению — менеджер и техадмин.
- Вход с позиции (`?event=`) фиксирует позицию: колонка «Мероприятие» в файле не используется.
- Строки превью хранятся в сессии между шагами.
- Подтверждение блокируется, пока в файле есть мероприятия, которых нет в системе: «Сначала
  создайте мероприятие(я) …».
- Повторный импорт обновляет изменившиеся заявки и пишет ленту «🔔 Изменения по заявкам» на
  карточке позиции.

## UX: известные проблемы и идеи

- Кнопка «📥 Загрузить заявки» на карточке видна тимлиду позиции, но экран доступен только
  менеджеру. ⚠ баг? (по измерению доступа)
- Возврат на `/applications/import/` GET-ом снова показывает старое превью из сессии.
