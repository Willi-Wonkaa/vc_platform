# Добавить желающих

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `volunteer_wish_add` → `/wishes/add/` |
| Вьюха | `blog.views.volunteer_wishes.volunteer_wish_add` (`blog/views/volunteer_wishes.py:40`) |
| Шаблоны | `blog/volunteer_wish_form.html`<br>`blog/partials/_volunteer_wish_form.html`<br>`blog/partials/_modal_form.html` |
| Доступ | `login_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [modal-form](../components/ui/modal-form.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `add_wishes_from_message` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_group_detail`](event_group_detail.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

Вставить сообщение из чата («хочет на следующий забег…») — система сама вытащит людей в [табличку желающих](volunteer_wishes.md).

## Что видит пользователь

Модалку «Добавить желающих» с полем текста сообщения и кнопкой «Записать».

## Действия и куда они ведут

- «Записать» → «Записано новых: N, уже были в табличке: M.», переход в [табличку](volunteer_wishes.md) на вкладку «Мои».
- Никого не нашлось → «Не нашёл ни @юзернейма, ни телефона, ни ФИО рядом со словом «хочет».»

## Бизнес-правила

- Тимлид или менеджер/техадмин, иначе 403.
- Разбор — `add_wishes_from_message` (источник `web`); дубли отмечаются, а не создаются заново.
- В боте то же делает кнопка «🙋 Желающие».

## UX: известные проблемы и идеи

- Нет.
