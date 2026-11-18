# Правка явки

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `participation_edit` → `/participations/<int:participation_id>/edit/` |
| Вьюха | `blog.views.participations.participation_edit` (`blog/views/participations.py:99`) |
| Шаблоны | `blog/participation_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `login_required`, `can_process_applications` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal-form](../components/ui/modal-form.md) |
| Сервисы и данные | `apply_churn_activity_decay` ([services.stats](../components/py/services.stats.md))<br>`apply_churn_no_show` ([services.stats](../components/py/services.stats.md))<br>`can_process_applications` ([services.roles](../components/py/services.roles.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`recalc_user_aggregates` ([services.stats](../components/py/services.stats.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | — |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Ручная правка явки одного волонтёра на смене: статус, часы, «полная смена».

## Что видит пользователь

Модалку «Явка: ФИО» с полями статус, часы, полная смена.

## Действия и куда они ведут

- «Сохранить» → «Явка обновлена, статистика пересчитана.», возврат на
  [карточку позиции](event_detail.md).

## Бизнес-правила

- Право — тимлид позиции или менеджер (`can_process_applications`); завершённая позиция — 403.
- Если при статусе «был» часы изменены вручную, ставится `hours_overridden` — автопересчёт
  при смене времени смены их больше не затирает.
- После сохранения — `recalc_user_aggregates` (часы, счётчики).
- Переход в «не пришёл без уважительной» начисляет чарн за неявку; «был» — снижает чарн за
  активность.

## UX: известные проблемы и идеи

- Те же поля на карточке позиции правятся быстрыми кнопками «Был/Не был/Ув.» прямо в строке;
  эта модалка — запасной путь.
