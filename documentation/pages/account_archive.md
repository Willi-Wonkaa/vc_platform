# Удалённые аккаунты

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `account_archive` → `/settings/deleted-accounts/` |
| Вьюха | `blog.views.settings_hub.account_archive` (`blog/views/settings_hub.py:563`) |
| Шаблоны | `blog/account_archive.html` |
| Доступ | `tech_admin_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md) |
| Сервисы и данные | `archived_accounts` ([services.account_archive](../components/py/services.account_archive.md))<br>`purge_expired` ([services.account_archive](../components/py/services.account_archive.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`tech_special`](tech_special.md) |
| Куда ведёт | `account_archive_restore`, [`settings`](settings.md) |
<!-- generated:end -->

## Зачем страница

Корзина удалённых техадмином аккаунтов: восстановить со всеми данными в течение срока.

## Что видит пользователь

«Удалённые аккаунты», таблица: «Аккаунт», «Telegram», «Телефон», «Удалил», «Причина», «Когда», «Удалится навсегда», «Восстановить». Пусто — «Архив пуст».

## Действия и куда они ведут

- «Восстановить» → «Аккаунт „ФИО“ восстановлен со всеми данными.», переход в [профиль](profile_detail.md); ошибка — сообщение и возврат.

## Бизнес-правила

- Только техадмин.
- Срок хранения — `ARCHIVE_TTL` (докстринг: 30 дней); просроченные удаляются при открытии страницы.

## UX: известные проблемы и идеи

- Окончательное удаление происходит только при открытии страницы, не по расписанию.
