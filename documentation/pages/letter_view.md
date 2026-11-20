# Благодарственное письмо

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `letter_view` → `/profile/<int:user_id>/letters/<int:event_id>/` |
| Вьюха | `blog.views.profiles.letter_view` (`blog/views/profiles.py:348`) |
| Шаблоны | `blog/letter.html` |
| Доступ | `login_required`, `has_extended_access_to_profile`, `has_manager_access` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ⛔ · Волонтёр ⛔ · Тимлид (чужое меро) ⛔ · Тимлид (своё меро) ⛔ · Менеджер ⛔ · Техадмин ⛔ |
| Компоненты | — |
| Сервисы и данные | `events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`letter_context` ([services.letter_render](../components/py/services.letter_render.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`render_letter_pdf` ([services.letter_render](../components/py/services.letter_render.md))<br>`render_letter_png` ([services.letter_render](../components/py/services.letter_render.md)) |
| Пути CJM | [CJM — Менеджер](../journeys/manager-web.html) — «Благодарности» |
| Откуда ведут ссылки | [`profile_detail`](profile_detail.md) |
| Куда ведёт | [`profile_detail`](profile_detail.md) |
<!-- generated:end -->

## Зачем страница

Благодарственное письмо волонтёру за позицию — посмотреть и скачать. Письмо генерируется на
лету, PDF не хранится.

## Что видит пользователь

- Шаблон с PDF-фоном: просмотр — PNG-картинка (в модалке профиля), `?download=1` — PDF с именем
  «Письмо_ФИО_Меро.pdf».
- Старый HTML-шаблон: страница письма под печать или сохранение в PDF.

## Действия и куда они ведут

- Открывается из блока «Благодарственные письма» [профиля](profile_detail.md): название →
  просмотр, «скачать» → PDF. «⬇ Скачать все письма» — ZIP (`letters_download_all`).

## Бизнес-правила

- Доступ: сам волонтёр, менеджер/техадмин или тимлид с расширенным доступом; иначе 403.
- 403, если у позиции нет шаблона письма или у волонтёра нет явки `attended` на её сменах.
- В письмо подставляются часы (сумма по сменам с явкой) и даты первой и последней смены.
- Встраивание в iframe разрешено только с того же сайта (`SAMEORIGIN`).
- При ошибке рендера менеджер может открыть `?debug=1` и увидеть трейс (временная мера).

## UX: известные проблемы и идеи

- `?debug=1` отдаёт трейс исключения в ответе — помечено в коде как временное.
- Измерение доступа — ⛔ у всех: у тестовых ролей нет явки с письмом.
