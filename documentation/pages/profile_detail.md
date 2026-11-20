# Профиль

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `profile_detail` → `/profile/<int:user_id>/` |
| Вьюха | `blog.views.profiles.profile_detail` (`blog/views/profiles.py:113`) |
| Шаблоны | `blog/profile_self.html`<br>`blog/partials/_appearance_icon.html`<br>`blog/partials/_profile_completion.html`<br>`blog/partials/_experience_block.html`<br>`blog/profile_manage.html`<br>`blog/partials/_presence_icons.html`<br>`blog/partials/_volunteer_profile_fields.html` |
| Доступ | `login_required`, `can_manage_wishes`, `can_see_presence`, `can_view_questionnaire`, `has_extended_access_to_profile`, `has_manager_access`, `is_team_leader`, `is_temp_team_leader` |
| Доступ по ролям (измерено) | Гость 🔒 · Волонтёр без профиля ✅ · Волонтёр ✅ · Тимлид (чужое меро) ✅ · Тимлид (своё меро) ✅ · Менеджер ✅ · Техадмин ✅ |
| Компоненты | [confirm](../components/ui/confirm.md), [copy-text](../components/ui/copy-text.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `active_application_rows` ([services.applications](../components/py/services.applications.md))<br>`build_experience` ([services.experience](../components/py/services.experience.md))<br>`can_manage_wishes` ([services.volunteer_wishes](../components/py/services.volunteer_wishes.md))<br>`can_see_presence` ([services.user_presence](../components/py/services.user_presence.md))<br>`can_view_questionnaire` ([services.profile_completion](../components/py/services.profile_completion.md))<br>`earned_achievements_count` ([services.achievements](../components/py/services.achievements.md))<br>`event_shifts_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`event_staff_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`events_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`has_extended_access_to_profile` ([services.roles](../components/py/services.roles.md))<br>`has_manager_access` ([services.roles](../components/py/services.roles.md))<br>`is_team_leader` ([services.roles](../components/py/services.roles.md))<br>`is_temp_team_leader` ([services.roles](../components/py/services.roles.md))<br>`only_verification_missing` ([services.pgas_certificate](../components/py/services.pgas_certificate.md))<br>`participations_qs` ([data_controller.querysets](../components/py/data_controller.querysets.md))<br>`pgas_certificate_eligibility` ([services.pgas_certificate](../components/py/services.pgas_certificate.md))<br>`profile_comments` ([services.profile_completion](../components/py/services.profile_completion.md))<br>`profile_completion` ([services.profile_completion](../components/py/services.profile_completion.md))<br>`user_presence` ([services.user_presence](../components/py/services.user_presence.md)) |
| Пути CJM | [CJM — Тим-лидер](../journeys/team-leader-web.html) — «Профиль волонтёра»<br>[Волонтёр — сайт](../journeys/volunteer-web.html) — «Профиль» |
| Откуда ведут ссылки | [`account_merge_admin`](account_merge_admin.md), [`complete_profile`](complete_profile.md), [`dashboard`](dashboard.md), [`event_detail`](event_detail.md), [`event_group_detail`](event_group_detail.md), [`event_group_pool`](event_group_pool.md), [`event_sheet`](event_sheet.md), [`legacy_migration_group`](legacy_migration_group.md), [`letter_view`](letter_view.md), [`pending_applications`](pending_applications.md), [`profile_achievements`](profile_achievements.md), [`profile_actualize`](profile_actualize.md), [`profile_admin_edit`](profile_admin_edit.md), [`profile_edit`](profile_edit.md), [`profile_stats`](profile_stats.md), [`role_invitation_detail`](role_invitation_detail.md), [`user_list`](user_list.md), [`volunteer_wishes`](volunteer_wishes.md) |
| Куда ведёт | [`event_detail`](event_detail.md), [`event_list`](event_list.md), [`external_experience_add`](external_experience_add.md), `external_experience_delete`, [`external_experience_edit`](external_experience_edit.md), [`letter_view`](letter_view.md), `letters_download_all`, [`personal_qr`](personal_qr.md), [`pgas_certificate_issue`](pgas_certificate_issue.md), `pgas_request_verification`, `pgas_unverify_user`, `pgas_verify_user`, [`profile_achievements`](profile_achievements.md), `profile_admin_delete`, [`profile_admin_edit`](profile_admin_edit.md), [`profile_comment_add`](profile_comment_add.md), [`profile_edit`](profile_edit.md), `profile_make_team_leader`, [`profile_stats`](profile_stats.md), [`qr_scanner`](qr_scanner.md), `user_blacklist`, `user_unblacklist`, [`volunteer_wishes`](volunteer_wishes.md) |
<!-- generated:end -->

## Зачем страница

Профиль человека. Владельцу — личный кабинет (сводка, заявки, опыт, письма, справка ПГАС);
менеджеру и тимлиду — карточка волонтёра для решений по набору.

## Что видит пользователь

Это два разных шаблона: свой профиль — `profile_self.html`, чужой — `profile_manage.html`.

**Свой профиль (любой вошедший):**
- кнопки «Мой QR-код» (модалка), «Сканер QR» (если есть право), «Пожелания» (если может
  управлять пожеланиями), «🏅 Достижения» со счётчиком, «📊 Моя статистика», «✎ Редактировать»;
- индикатор заполненности профиля, ник Telegram;
- плитки: часы всего/за сезон, мероприятия всего/за сезон, смены всего/за сезон, внешние мероприятия;
- «Активные заявки» — заявки на не прошедшие позиции со статусами; если пусто — «К мероприятиям»;
- «🎖️ Мой опыт» — участия центра и внешний опыт (добавить / изменить / удалить);
- «Благодарственные письма» (просмотр, скачать, «⬇ Скачать все письма» — если у писем есть PDF-фон);
- «Справка ВЦ для ПГАС» — «Получить справку», либо «Запросить верификацию» / «Заполнить профиль».

**Чужой профиль:**
- все: ФИО, кнопки «Достижения» и «Статистика» (откроются только при расширенном доступе);
- плашки ролей (менеджер, тимлид, «временный» тимлид — только менеджеру);
- **расширенный доступ** (менеджер/техадмин или тимлид в контексте своего мероприятия):
  «📨 Заявки на смены» (функции, смены, статусы решений), «Инфо» (ФИО, контакты, VK, даты
  назначения ролей), «Анкета волонтёра», таблица «Опыт и заявки» (все заявки, включая
  отклонённые и отменённые, явка, часы, внешний опыт), благодарственные письма;
- **комментарии** «🔒 Комментарии к волонтёру» — менеджеру и тимлиду с расширенным доступом;
- **менеджер и техадмин:** справа от ФИО две маленькие иконки — «сайт» и «бот» (REQ-UI-002):
  цветная — человек хотя бы раз заходил на платформу / начинал диалог с ботом, серая — нет;
  подсказка — когда последний раз был на сайте и когда начат диалог с ботом. На своём
  профиле, а также волонтёру и тимлиду иконки не показываются;
- **менеджер:** «В ЧС» / «✅ Вывести из ЧС», «Сделать тимлидом» для временного, «🔒 История чарна»;
- **техадмин:** «✏️ Редактировать профиль», «🗑️ Удалить».

## Действия и куда они ведут

- «Мой QR-код» → [личный QR](personal_qr.md); «Сканер QR» → [сканер](qr_scanner.md);
  «Пожелания» → [пожелания волонтёров](volunteer_wishes.md).
- «Достижения» → [достижения](profile_achievements.md); «Статистика» → [статистика](profile_stats.md).
- «Редактировать» → [правка профиля](profile_edit.md); техадмин — [правка чужого профиля](profile_admin_edit.md).
- Опыт → [добавить](external_experience_add.md) / [изменить](external_experience_edit.md) / удалить.
- Письмо → [просмотр письма](letter_view.md); «Скачать все» → ZIP `letters_download_all`.
- «Получить справку» → [выдача справки ПГАС](pgas_certificate_issue.md); «Запросить верификацию»
  → `pgas_request_verification`.
- Комментарий → модалка [добавления комментария](profile_comment_add.md).
- Строки заявок → [карточка позиции](event_detail.md).

## Бизнес-правила

- Волонтёр не видит комментарии о себе никогда.
- Тимлид может прокомментировать только в привязке к своим незавершённым позициям; менеджер — к любым.
- «Активные заявки» исключают отменённые и позиции со статусом «прошло»/«завершено».
- В «Опыте и заявках» часы считаются по участиям смен заявки; у отклонённых/отменённых — 0.
- Письма: только мероприятия с явкой и заданным шаблоном письма.
- «Временный тимлид» виден только менеджерам и техадмину.
- Иконки «сайт/бот» (`blog/services/user_presence.py`): сайт — `last_login` или журнал сайта
  не из-под техадмина (вход техадмина «под пользователем» `last_login` не меняет); бот — пинги
  и журнал бота (в т.ч. по цифровому telegram_id до регистрации) или Telegram, подтверждённый
  через бота. Сам цифровой telegram_id (Login Widget) и служебные `web:*` диалогом не считаются.

## UX: известные проблемы и идеи

- Кнопки выдачи/отзыва верификации ПГАС в шаблоне выключены (`{% if False %}`), хотя URL
  `pgas_verify_user` / `pgas_unverify_user` существуют. ⚠ баг? (возможно, осознанно)
- Волонтёр на чужом профиле видит кнопки «Достижения»/«Статистика», которые приводят к отказу
  в доступе. ⚠ баг?
