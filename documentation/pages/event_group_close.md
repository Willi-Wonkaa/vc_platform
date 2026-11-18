# Закрыть всё мероприятие

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `event_group_close` → `/events/groups/<int:group_id>/close/` |
| Вьюха | `blog.views.events.event_group_close` (`blog/views/events.py:1022`) |
| Шаблоны | `blog/event_group_close.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md) |
| Сервисы и данные | `close_group_positions` ([services.event_closing](../components/py/services.event_closing.md))<br>`event_groups_qs` ([data_controller.event_groups](../components/py/data_controller.event_groups.md))<br>`unfinished_positions` ([services.event_closing](../components/py/services.event_closing.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Закрыть всё мероприятие» |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | [`event_group_detail`](event_group_detail.md) |
<!-- generated:end -->

## Зачем страница

Завершить сразу все готовые позиции мероприятия (REQ-EVT-003), не заходя в каждую.

## Что видит пользователь

Название мероприятия и карточка на каждую незавершённую позицию: чеклист готовности (явка, выходы,
дни прошли, заявки обработаны, профили у одобренных) и, если позиция готова, поле «Людей получили
помощь» (предзаполнено, если число уже есть). Неготовая — «Не готова — будет пропущена».
Кнопки «Отмена» и «Завершить готовые позиции» (подтверждение `data-confirm`). Если все позиции
уже завершены — «Все позиции мероприятия уже завершены.»

## Действия и куда они ведут

- «Завершить готовые позиции» → готовые с числом завершаются; сообщения «Завершено позиций: N» и
  «Пропущено: M: причины»; возврат на [мероприятие](event_group_detail.md).
- «Отмена» → [мероприятие](event_group_detail.md).

## Бизнес-правила

- Только менеджер/техадмин (тимлиду и волонтёру — 403).
- Пропускаются позиции, не прошедшие чеклист, и без числа людей (нет ни введённого, ни сохранённого).
- Завершение каждой позиции — как в [`event_close`](event_close.md): статус `finished`, достижения
  «был на меро» и пересчёт участникам с явкой (`blog/services/event_closing.py`).
- Собственного состояния «завершено» у мероприятия нет — оно выводится из позиций.
