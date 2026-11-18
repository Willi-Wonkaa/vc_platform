# Справка для ПГАС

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

Выдать справку волонтёрского центра для ПГАС (повышенная стипендия) за выбранный период и
мероприятия.

## Что видит пользователь

«📄 Справка ВЦ для ПГАС», поля «С даты» / «По дату», кнопка «Показать мероприятия», список
«Мероприятия» с явкой за период (выбор n из m, все отмечены) и «Сгенерировать справку (PDF)».
Нет мероприятий — «Нет мероприятий с участием за выбранный период.»

## Действия и куда они ведут

- «Показать мероприятия» → перерисовка списка за диапазон.
- «Сгенерировать справку (PDF)» → скачивание PDF. Ошибки: «Не выбрано ни одного мероприятия с
  участием.», «Не удалось сгенерировать справку. Попробуйте позже.»

## Бизнес-правила

- Менеджер — на любого волонтёра; сам волонтёр — на себя, только если выполнены условия
  (`pgas_certificate_eligibility`), иначе «Не хватает: …» и возврат в [профиль](profile_detail.md).
- Остальным — 403 «Нет доступа к выдаче справки для этого профиля.»
- В справку попадают только мероприятия с явкой; без дат период — «всё время».
- Шаблон справки — `.docx` из [Настроек](settings.md) (вкладка «Шаблон справки ПГАС»).

## UX: известные проблемы и идеи

- Измерение показывает ⛔ для волонтёра: у тестового волонтёра не выполнены условия, хотя путь
  для владельца в коде есть.
