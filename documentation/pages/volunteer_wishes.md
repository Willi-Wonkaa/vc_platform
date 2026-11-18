# Табличка желающих

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `volunteer_wishes` → `/wishes/` |
| Вьюха | `blog.views.volunteer_wishes.volunteer_wishes` (`blog/views/volunteer_wishes.py:23`) |
| Шаблоны | `blog/volunteer_wishes.html`<br>`blog/partials/_table_search.html`<br>`blog/partials/_volunteer_wishes_table.html` |
| Доступ | `login_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md), [table-search](../components/ui/table-search.md) |
| Сервисы и данные | `hide_days` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`wishes_list` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`profile_detail`](profile_detail.md), [`volunteer_wish_add`](volunteer_wish_add.md), `volunteer_wish_delete`, [`volunteer_wish_edit`](volunteer_wish_edit.md), `volunteer_wish_take`, [`volunteer_wish_take_shift`](volunteer_wish_take_shift.md), `volunteer_wish_untake` |
<!-- generated:end -->

## Зачем страница

«Табличка желающих» — люди, которые заранее попросились на следующий забег (обычно в чате).
Тимлиды и менеджеры собирают их в одном месте и забирают в смены. Подробно — в
[volunteer-wishes.md](../volunteer-wishes.md).

## Что видит пользователь

- Ссылка «Профиль», «Табличка желающих», «+ Добавить желающих», пояснение (сколько дней висит
  «Забрали», что в боте есть кнопка «🙋 Желающие»).
- Вкладки «Желающие», «Мои», «Архив забранных»; кнопка «Скрыть/Показать забранных» (кроме архива).
- Поиск и таблица: «Человек» (или «нет на платформе», если аккаунт не найден), «Мероприятие»,
  «День», «Позиция», «Добавил», «Статус» и действия «✓ Забрали», «В смену…», «✎»,
  «↩ Вернуть в желающие».

## Действия и куда они ведут

- «+ Добавить желающих» → модалка: вставить сообщение; разбор находит @юзернеймы, телефоны и ФИО
  рядом со словом «хочет». Итог «Записано новых: N, уже были в табличке: M.», переход на вкладку «Мои».
- «✓ Забрали» → `volunteer_wish_take` (договорились без заявки).
- «В смену…» → [забрать в смену](volunteer_wish_take_shift.md).
- «✎» → [правка строки](volunteer_wish_edit.md).
- «↩ Вернуть в желающие» → снять «Забрали» (заявка в смене, если была, остаётся).

## Бизнес-правила

- Доступ — тимлид или менеджер/техадмин (`can_manage_wishes`), иначе 403.
- «Забрали» висит `wish_taken_hide_days` дней из `Const` (по умолчанию 3) или до конца
  мероприятия, потом строка уходит в архив.
- На [странице мероприятия](event_group_detail.md) желающие подбираются автоматически по
  названию или датам.

## UX: известные проблемы и идеи

- В пояснении кнопка названа «✓ Забрал», в таблице — «✓ Забрали».
