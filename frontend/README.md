# React — этап 1 переноса веб-интерфейса

React 19, JSX, esbuild. Django 5.2 остаётся сервером, источником данных, URL,
сессий, CSRF, прав и валидации. Не вводим JWT, DRF или отдельный сервер фронтенда.

## Запуск

Node.js 22+:

```bash
npm --prefix frontend install
npm --prefix frontend test
npm --prefix frontend run build
python manage.py collectstatic --noinput
python manage.py check
python manage.py test blog.tests.test_react_pages blog.tests.test_guest_landing blog.tests.test_public_and_profile blog.tests.test_views_smoke
```

Dockerfile собирает React на отдельном Node-этапе и переносит bundle в статику
Django. Сборка не использует CDN; в браузере загружается один same-origin файл
с версией WhiteNoise. Без сборки сохраняется исходный Django HTML. Версии
прямых зависимостей закреплены, lockfile пока отсутствует — его следует создать
и проверить в среде с доступом к npm.

## Что перенесено

| Маршрут Django | Компонент |
|---|---|
| dashboard (гость) | PublicEvents / GuestHero |
| public_event_list | PublicEvents |
| public_event_detail | PublicEvent |
| dashboard (после входа) | Dashboard |
| event_list | EventList / DataTable |
| personal_qr | PersonalQR / QRCodeView |
| login | Login / Form / FormField |
| register | Register / Form / FormField |

Серверные шаблоны остаются fallback на период миграции. Каждый из трёх шаблонов
передаёт React строго ограниченный JSON через json_script; JSX не получает
целые модели, не решает ACL и не генерирует маршруты самостоятельно. Существующие
data-modal и data-tour сохранены. React монтируется только после успешного
рендера; при soft-navigation размонтирует удалённые корни и монтирует новые.

## Статус

Это первый этап, а не полная миграция. Оболочка (base.html), сложные модальные формы, личный профиль, карточки внутренних мероприятий, таблицы,
отчётность, QR и служебные страницы пока работают на Django Templates.
Сначала нужно подтвердить паритет в браузере для гостя, волонтёра, тимлида
и менеджера; затем переносить компоненты по доменам. Оформление на этом
этапе намеренно сохраняется, визуальный редизайн — отдельная задача.

См. [план миграции](../documentation/react-migration.md).

## Общая таблица

DataTable поддерживает полную локальную выборку, поиск через существующий window.searchMatches,
трёхфазную сортировку и скрытие/возврат столбцов. Чистые операции VCTableOrder общие для Django и React.
Не применять к неполным серверным выборкам: пользователи, серверные фильтры, ETag и подгрузка остаются
в исходном компоненте до проверенного адаптера. QRCodeView использует защищённый URL PNG, без токена в JSON.

## Формы авторизации

Login и Register используют общие Form, FormField, FormErrors и SubmitButton.
Нативный POST, CSRF, next, сообщения Django и серверная валидация сохраняются.
DjangoWidget — переходный адаптер только для доверенного BoundField.as_widget();
старые маски/календарь/переключатель пароля остаются единственным владельцем их DOM.
Генератор пароля вынесен из inline-script в password-generator.js; оба представления
используют один инициализатор. Секреты не передаются в payload. Проверить браузерный
паритет перед снятием fallback; сложные модалки и серверная пагинация ещё не перенесены.

## Расширение миграции

React + fallback: complete_profile, account_link, profile_stats, organization_detail,
organizer_detail, role_invitation_list, event_archive. Общие Content (PageHeader,
CardHeading, EmptyState, PostAction, TelegramLink, AppearanceIcon), PeriodStatCard,
DataTable (в том числе без сортировки) и Form. Раздельные payload-модули
react_profile.py / react_directory.py. Серверный поиск и сложные модалки не заменены.

- `Achievements` использует общие `AchievementCard` / `AchievementPopup`; поведение пока принадлежит `initAchievementPopup`.
