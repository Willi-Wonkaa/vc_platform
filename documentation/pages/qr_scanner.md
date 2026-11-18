# /management/scanner/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `qr_scanner` → `/management/scanner/` |
| Вьюха | `blog.views.qr_attendance.qr_scanner` (`blog/views/qr_attendance.py:27`) |
| Шаблоны | `blog/qr_scanner.html` |
| Доступ | `login_required`, `can_scan`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [modal](../components/ui/modal.md), [qr-scanner](../components/ui/qr-scanner.md) |
| Сервисы и данные | `can_scan` ([services.qr_attendance](../components/py/services.qr_attendance.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`scanner_grants_qs` ([data_controller.qr_attendance](../components/py/data_controller.qr_attendance.md)) |
| Пути CJM | [CJM — Жизненный цикл мероприятия](../journeys/event-web.html) — «Проходит» |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`qr_scanner_grant`](qr_scanner_grant.md), `qr_scanner_revoke` |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
