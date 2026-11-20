# /tech/special/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `tech_special` → `/tech/special/` |
| Вьюха | `blog.views.tech_special.tech_special` (`blog/views/tech_special.py:7`) |
| Шаблоны | `blog/tech_special.html` |
| Доступ | `tech_admin_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ✅ |
| Компоненты | [chip-select](../components/ui/chip-select.md), [chip-single](../components/ui/chip-single.md), [user-picker](../components/ui/user-picker.md) |
| Сервисы и данные | — |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`tech_notifications`](tech_notifications.md), [`tech_ports`](tech_ports.md) |
| Куда ведёт | [`account_archive`](account_archive.md), [`account_merge_admin`](account_merge_admin.md), [`analytics_dashboard`](analytics_dashboard.md), [`analytics_journeys`](analytics_journeys.md), `tech_impersonate_start`, [`tech_notifications`](tech_notifications.md), [`tech_ports`](tech_ports.md) |
<!-- generated:end -->

## Зачем страница

Единое место исключительных инструментов техадмина, главное из них — вход под пользователем (REQ-ADM-001).

## Что видит пользователь

«Спец. возможности»: карточки «Объединить аккаунты», «Удалённые аккаунты», «Порты прода», «Аналитика», «Граф путей» (→ [граф путей](analytics_journeys.md)) и блок «Войти под пользователем» с выбором человека (user-picker, одиночный) и кнопкой «Войти». В сессии «под пользователем» на всех страницах сверху плашка «Вы вошли как <ФИО> (через спец. возможности)» и «Вернуться в свой аккаунт».

## Действия и куда они ведут

- «Войти» → сессия становится сессией выбранного человека, переход на главную. Ошибки: «Выберите пользователя.», «Это ваш собственный аккаунт.», «Нельзя войти под другим техническим администратором.», «Пользователь заблокирован — вход под ним недоступен.»
- «Вернуться в свой аккаунт» (POST) → снова техадмин, переход на эту страницу. Если права техадмина уже сняты — выход из системы.

## Бизнес-правила

- Только техадмин, остальным 403.
- Действия в сессии разрешены; в логах (`vc.web`, `vc.db`, `InteractionLog.detail`) помечены `[via admin=<id>]` / `impersonated_by` (REQ-ADM-002). Начало и конец — отдельные записи и событие техбота.

## UX: известные проблемы и идеи

- Нет.
