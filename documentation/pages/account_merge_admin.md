# Объединение аккаунтов

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `account_merge_admin` → `/settings/account-merge/` |
| Вьюха | `blog.views.settings_hub.account_merge_admin` (`blog/views/settings_hub.py:533`) |
| Шаблоны | `blog/account_merge_admin.html` |
| Доступ | `tech_admin_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | `admin_merge_accounts` ([services.account_merge](../components/py/services.account_merge.md))<br>`get_user_by_id` ([data_controller.users](../components/py/data_controller.users.md))<br>`merge_preview` ([services.account_merge](../components/py/services.account_merge.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`tech_special`](tech_special.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md), [`settings`](settings.md) |
<!-- generated:end -->

## Зачем страница

Слить два аккаунта одного человека (дубли) в один.

## Что видит пользователь

«Объединение аккаунтов», пояснение (останется аккаунт с бо́льшими правами, иначе — где больше данных), поля «Первый аккаунт» / «Второй аккаунт», «Показать, что получится». После предпросмотра — «Останется: …», «Будет удалён: …», таблица «Поле / Остаётся / Удаляемый / Итог», капча и «Объединить аккаунты».

## Действия и куда они ведут

- «Объединить» с верной капчей → «Аккаунты объединены: остался „ФИО“.», переход в [профиль](profile_detail.md) оставшегося.
- Ошибки: «Выберите два разных аккаунта.», «Неверный ответ на пример — объединение отменено.»

## Бизнес-правила

- Только техадмин.
- Если техадмин объединяет собственный дубль, его сессия переключается на оставшийся аккаунт.

## UX: известные проблемы и идеи

- Нет.
