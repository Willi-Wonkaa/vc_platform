# Дозаполнение профиля

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `complete_profile` → `/profile/complete/` |
| Вьюха | `blog.views.profiles.profile_edit` (`blog/views/profiles.py:10`) |
| Шаблоны | `blog/profile_edit.html`<br>`blog/partials/_profile_completion.html`<br>`blog/partials/_profile_form_field.html`<br>`blog/partials/_tshirt_size_guide.html` |
| Доступ | `login_required`, `can_apply` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `application_missing_fields` ([services.roles](../components/py/services.roles.md))<br>`can_apply` ([services.roles](../components/py/services.roles.md))<br>`recalc_user_achievements` ([services.achievements](../components/py/services.achievements.md))<br>`revoke_verification_if_changed` ([services.pgas_certificate](../components/py/services.pgas_certificate.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Дозаполнить анкету» |
| Откуда ведут ссылки | — |
| Куда ведёт | [`profile_admin_edit`](profile_admin_edit.md), [`profile_detail`](profile_detail.md), [`profile_edit`](profile_edit.md), `verify_telegram_start` |
<!-- generated:end -->

## Зачем страница

Дозаполнение профиля перед первой заявкой. Это алиас [редактирования профиля](profile_edit.md):
`complete_profile = profile_edit`, поведение и шаблон те же.

## Что видит пользователь

То же, что на [правке профиля](profile_edit.md): плашка недостающих полей, блок Telegram, форма
из трёх разделов.

## Действия и куда они ведут

- «Сохранить» с полным профилем → «Профиль заполнен — теперь можно подавать заявки.» и возврат
  по `next` (обычно к подаче заявки) или в [профиль](profile_detail.md).

## Бизнес-правила

См. [profile_edit](profile_edit.md): обязательны ФИО и хотя бы один способ связи (REQ-APP-002); смена ФИО/TG снимает
верификацию ПГАС; при полном профиле пересчитываются достижения.

## UX: известные проблемы и идеи

- Два URL на один экран; заголовок страницы одинаков («Мой профиль — редактирование»), отдельного
  приветственного текста для дозаполнения нет.
