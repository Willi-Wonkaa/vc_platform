# Подключение Google Таблиц

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `google_sheets_settings` → `/settings/google-sheets/` |
| Вьюха | `blog.views.event_sheets.google_sheets_settings` (`blog/views/event_sheets.py:66`) |
| Шаблоны | `blog/google_sheets_settings.html` |
| Доступ | `manager_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `google_sheets_connection` ([data_controller.event_sheets](../components/py/data_controller.event_sheets.md))<br>`save_credentials` ([services.google_sheets](../components/py/services.google_sheets.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`event_sheet`](event_sheet.md) |
| Куда ведёт | [`event_list`](event_list.md) |
<!-- generated:end -->

## Зачем страница

Подключить сервисный аккаунт Google для чтения и записи таблиц смен.

## Что видит пользователь

«Подключение Google Таблиц», «К мероприятиям», пояснение (один аккаунт на все мероприятия; публичный XLSX читается без ключа), строка «Подключён аккаунт: …» и форма загрузки JSON-ключа, «Сохранить подключение».

## Действия и куда они ведут

- «Сохранить подключение» → «Ключ Google сохранён. Выдайте показанному аккаунту доступ редактора к таблице.»

## Бизнес-правила

- Только менеджер/техадмин.
- Ключ — один на систему (`save_credentials`).

## UX: известные проблемы и идеи

- Доступ к ключу у любого менеджера, а не только у техадмина — стоит проверить, так ли задумано.
