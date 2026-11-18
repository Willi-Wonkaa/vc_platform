# Заявка на мероприятие (пул)

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `pool_request_create` → `/events/groups/<int:group_id>/pool/apply/` |
| Вьюха | `blog.views.application_pool.pool_request_create` (`blog/views/application_pool.py:38`) |
| Шаблоны | `blog/application_form.html`<br>`blog/partials/_application_form_body.html` |
| Доступ | `login_required`, `can_apply` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ↪ · Волонтёр ↪ · Тимлид (чужое меро) ↪ · Тимлид (своё меро) ↪ · Менеджер ↪ · Техадмин ↪ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [modal](../components/ui/modal.md), [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `application_missing_fields` ([services.roles](../components/py/services.roles.md))<br>`can_apply` ([services.roles](../components/py/services.roles.md))<br>`my_request` ([services.application_pool](../components/py/services.application_pool.md))<br>`open_days` ([services.application_pool](../components/py/services.application_pool.md))<br>`request_day_list` ([services.application_pool](../components/py/services.application_pool.md))<br>`submit_request` ([services.application_pool](../components/py/services.application_pool.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Заявка на мероприятие (пул)» |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md) |
| Куда ведёт | [`application_cancel`](application_cancel.md) |
<!-- generated:end -->

## Зачем страница

Подать заявку на всё мероприятие, а не на позицию (REQ-APP-003): отметить дни и написать комментарий.

## Что видит пользователь

Модалку с мероприятием, выбором дней (chip-select; только будущие дни с открытым набором) и необязательным комментарием. Если заявка уже есть — те же поля с текущими значениями.

## Действия и куда они ведут

- «Отправить заявку» / «Сохранить» → возврат на [страницу мероприятия](event_group_detail.md), плашка об успехе.
- Профиль не заполнен → плашка и ссылка на заполнение профиля (как при подаче на позицию).
- Отмена своей заявки — POST `pool_request_cancel`.

## Бизнес-правила

- Одна активная заявка на человека и мероприятие; повторная подача меняет дни и комментарий.
- Чёрный список и закрытый набор — отказ.

## UX: известные проблемы и идеи

- Старая подача «на позицию» пока остаётся рядом.
