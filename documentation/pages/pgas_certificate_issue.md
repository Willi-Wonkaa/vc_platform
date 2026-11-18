# /profile/<int:user_id>/pgas-certificate/issue/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `pgas_certificate_issue` → `/profile/<int:user_id>/pgas-certificate/issue/` |
| Вьюха | `blog.views.pgas.pgas_certificate_issue` (`blog/views/pgas.py:61`) |
| Шаблоны | `blog/pgas_certificate_issue.html`<br>`blog/partials/_pgas_placeholder_guide.html` |
| Доступ | `login_required`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [datepicker](../components/ui/datepicker.md) |
| Сервисы и данные | `certificate_response` ([services.pgas_pdf](../components/py/services.pgas_pdf.md))<br>`collect_events` ([services.pgas_certificate](../components/py/services.pgas_certificate.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`pgas_certificate_eligibility` ([services.pgas_certificate](../components/py/services.pgas_certificate.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | — |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
