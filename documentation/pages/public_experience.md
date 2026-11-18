# Публичный опыт волонтёра

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| URL | `public_experience` → `/profile/exp/<uuid:token>/` |
| Вьюха | `blog.views.profiles.public_experience` (`blog/views/profiles.py:57`) |
| Шаблоны | `blog/public_experience.html`<br>`blog/partials/_experience_block.html` |
| Доступ | без проверок в коде вьюхи |
| Доступ по ролям (измерено) | Гость · · Волонтёр без профиля · · Волонтёр · · Тимлид (чужое меро) · · Тимлид (своё меро) · · Менеджер · · Техадмин · |
| Компоненты | [copy-text](../components/ui/copy-text.md), [modal](../components/ui/modal.md), [sortable-table](../components/ui/sortable-table.md) |
| Сервисы и данные | `build_experience` ([services.experience](../components/py/services.experience.md)) |
| Пути CJM | ⚠ экран не входит ни в один путь CJM |
| Откуда ведут ссылки | — |
| Куда ведёт | [`event_detail`](event_detail.md), [`external_experience_add`](external_experience_add.md), `external_experience_delete`, [`external_experience_edit`](external_experience_edit.md) |
<!-- generated:end -->

## Зачем страница

Публичная страница волонтёрского опыта по ссылке «Скопировать опыт» — показать опыт
организаторам без входа в систему.

## Что видит пользователь

ФИО, строку «Участвовал(а) в N мероприятиях» и блок опыта (участия центра и внешний опыт) без
кнопок редактирования.

## Действия и куда они ведут

- Названия мероприятий центра ведут на [карточку позиции](event_detail.md), которая требует входа.

## Бизнес-правила

- Открывается по постоянному UUID `experience_token` пользователя; неверный токен — 404.
- Персональные данные и комментарии не показываются.

## UX: известные проблемы и идеи

- Ссылки на позиции для внешнего читателя ведут на вход. (не проверено, выводятся ли ссылки при `can_edit=False`)
- Перевыпуска токена в интерфейсе нет (не проверено) — отозвать разосланную ссылку нельзя.
