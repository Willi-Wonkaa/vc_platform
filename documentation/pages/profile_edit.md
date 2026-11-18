# /profile/edit/

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_edit` → `/profile/edit/` |
| Вьюха | `blog.views.profiles.profile_edit` (`blog/views/profiles.py:10`) |
| Шаблоны | `blog/profile_edit.html`<br>`blog/partials/_profile_completion.html`<br>`blog/partials/_profile_form_field.html`<br>`blog/partials/_tshirt_size_guide.html` |
| Доступ | `login_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `account_is_complete` ([services.roles](../components/py/services.roles.md))<br>`account_missing_fields` ([services.roles](../components/py/services.roles.md))<br>`recalc_user_achievements` ([services.achievements](../components/py/services.achievements.md))<br>`revoke_verification_if_changed` ([services.pgas_certificate](../components/py/services.pgas_certificate.md)) |
| Пути CJM | [Волонтёр — сайт](../journeys/volunteer-web.html) — «Редактировать профиль» |
| Откуда ведут ссылки | [`complete_profile`](complete_profile.md), [`profile_actualize`](profile_actualize.md), [`profile_admin_edit`](profile_admin_edit.md), [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`profile_admin_edit`](profile_admin_edit.md), [`profile_detail`](profile_detail.md), `verify_telegram_start` |
<!-- generated:end -->

## Зачем страница

## Что видит пользователь

## Действия и куда они ведут

## Бизнес-правила

## UX: известные проблемы и идеи
