# Редактирование профиля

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

Правка собственного профиля и точка дозаполнения перед подачей заявки.

## Что видит пользователь

- «Редактирование профиля», кнопка «← К профилю», индикатор заполненности.
- Если не хватает обязательных для заявки полей — плашка «Не хватает для заявок: …».
- Блок Telegram: ник и статус «подтверждён» / «не подтверждён» / «не привязан», кнопка
  «Подтвердить телеграм» (уводит в бота).
- Форма в трёх разделах: «Основная информация» (имя, фамилия, отчество, юзернейм, дата
  рождения, пол, о себе), «Контакты» (Telegram, телефон, почта, VK, Instagram, удобные способы
  связи), «Волонтёрство» (будни днём, опыт, мотивация, знакомые позиции, задачи, желание стать
  тимлидом, размер футболки, ID Добро.ру или «Добро.ру нет»).

## Действия и куда они ведут

- «Сохранить» → при полном профиле — «Профиль обновлён.» (или «Профиль заполнен — теперь можно
  подавать заявки.» в первый раз) и возврат по `next` или в [профиль](profile_detail.md).
- Неполный профиль сохраняется, но остаётся на странице с «Чтобы подавать заявки, заполните: …».
- «Подтвердить телеграм» → `verify_telegram_start` → бот.

## Бизнес-правила

- Обязательно для заявки: ФИО (имя), Telegram (ник или реальный tg-id), телефон. В форме
  обязательны имя, телефон и хотя бы один способ связи.
- `next` возвращает только на тот же хост.
- Смена ФИО/Telegram снимает верификацию ПГАС с предупреждением.
- При полном профиле пересчитываются достижения (в т.ч. «Профиль заполнен на 100%»).

## UX: известные проблемы и идеи

- Тот же шаблон используется техадмином для [чужого профиля](profile_admin_edit.md).
- `complete_profile` — тот же обработчик под другим URL ([complete_profile](complete_profile.md)).
