# Отмена заявки

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `application_cancel` → `/applications/<int:application_id>/cancel/` |
| Вьюха | `blog.views.applications.application_cancel` (`blog/views/applications.py:215`) |
| Шаблоны | `blog/application_cancel_form.html` |
| Доступ | `login_required`, `can_cancel_application` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ⛔ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `application_shift_list` ([services.applications](../components/py/services.applications.md))<br>`can_cancel_application` ([services.applications](../components/py/services.applications.md))<br>`cancel_application` ([services.applications](../components/py/services.applications.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`application_create`](application_create.md), [`application_edit`](application_edit.md), [`pool_request_create`](pool_request_create.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Отказ волонтёра от заявки целиком или от части смен — с обязательной причиной.

## Что видит пользователь

Модалку «Отменить заявку на «<позиция>»»: галочки смен заявки (подсказка «Снимите галочку со
смен, на которые всё-таки придёте»), поле причины и красную кнопку «Отменить заявку». Перед
отправкой — подтверждение «Вы уверены…».

## Действия и куда они ведут

- Отправка со всеми сменами → «Заявка отменена.»; с частью — «Вы отказались от выбранных смен —
  остальные смены заявки в силе.». Возврат на исходную страницу.
- Поздно (до смены меньше `late_cancel_hours`) → «Отменить заявку можно не позднее чем за N ч. …
  обратитесь к тим-лидеру или менеджеру напрямую.» и переход на [главную](dashboard.md).
- Неактивная заявка → «Эта заявка уже неактивна.»

## Бизнес-правила

- Только своя заявка (чужая — 404).
- Порог `late_cancel_hours` — из таблицы `Const`; правило общее с ботом
  (`can_cancel_application`) и проверяется повторно по выбранным сменам.
- После отмены пересчитываются агрегаты пользователя (`recalc_user_aggregates`).

## UX: известные проблемы и идеи

- Подтверждение сделано инлайновым `onsubmit="return confirm(…)"` в шаблоне — нарушает правило
  «поведение только в static/blog/js по data-*». ⚠ баг?
- Измерение доступа по ролям — ⛔ у всех (нет своей заявки у тестовых ролей).
