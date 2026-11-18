# Правка чужого профиля (техадмин)

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_admin_edit` → `/profile/<int:user_id>/admin-edit/` |
| Вьюха | `blog.views.profiles.profile_admin_edit` (`blog/views/profiles.py:506`) |
| Шаблоны | `blog/profile_edit.html`<br>`blog/partials/_profile_completion.html`<br>`blog/partials/_profile_form_field.html`<br>`blog/partials/_tshirt_size_guide.html` |
| Доступ | `tech_admin_required` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ✅ |
| Компоненты | — |
| Сервисы и данные | `account_missing_fields` ([services.roles](../components/py/services.roles.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | [`complete_profile`](complete_profile.md), [`profile_detail`](profile_detail.md), [`profile_edit`](profile_edit.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md), [`profile_edit`](profile_edit.md), `verify_telegram_start` |
<!-- generated:end -->

## Зачем страница

Техадмин правит чужой профиль (исправить ошибку в данных волонтёра).

## Что видит пользователь

Ту же форму, что [правка своего профиля](profile_edit.md), с заголовком «Редактирование
профиля: ФИО», плашкой недостающих полей и кнопкой «← К профилю». Кнопки «Подтвердить
телеграм» нет (она только для своего профиля).

## Действия и куда они ведут

- «Сохранить» → «Профиль „ФИО“ обновлён.», переход в [профиль](profile_detail.md) волонтёра.

## Бизнес-правила

- Только техадмин (`tech_admin_required`, список `ANALYTICS_ADMIN_TG_IDS`), не бизнес-роль менеджера.
- Действие пишется в лог `vc.web`.
- В отличие от правки своего профиля, здесь не снимается верификация ПГАС при смене ФИО/TG и не
  пересчитываются достижения.

## UX: известные проблемы и идеи

- Смена ФИО техадмином не снимает верификацию ПГАС, а та же смена владельцем — снимает. ⚠ баг?
