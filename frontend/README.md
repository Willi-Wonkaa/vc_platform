# React во фронтенде Волонтёрского центра

Веб-интерфейс использует React 19, JSX и esbuild. Django остаётся источником
данных, маршрутов, сессий, CSRF, прав и валидации. Текущее покрытие перечислено
в [плане миграции](../documentation/react-migration.md).

## Сборка и проверка

Нужны Node.js 22+ и рабочее окружение Django.

```bash
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
python manage.py collectstatic --noinput
python manage.py check
python manage.py docs sync
python manage.py docs check
python manage.py test blog.tests.test_react_pages blog.tests.test_react_navigation blog.tests.test_application_pool
python manage.py test blog.tests
```

Сборка локальная. Docker собирает один bundle на этапе Node и переносит его в статику
Django. WhiteNoise добавляет версию файла. Сборка нужна для экранов, которые уже работают
целиком на React. На экранах со страховкой она сохраняется при ошибке подключения корня.

## Подключение экрана

Укажи корень `data-react-page` в шаблоне и зарегистрируй его в `src/main.jsx`.
В `blog/templatetags/react_pages.py` подключи сериализатор со списком разрешённых
полей. Передай данные через `json_script`. При переносе существующего экрана сохраняй
его временную разметку в `data-react-fallback` до проверки паритета.
Для общей навигации несколько корней используют один `json_script` через
`data-react-props`. Сохрани ссылки и `data-*` контракты системы оформления, модалок и тура.

Переиспользуй `DataTable` для полных локальных наборов и `ServerTable` для списка
пользователей с серверным поиском, пагинацией и кешированием. `DjangoWidget` принимает
вывод отдельных `BoundField.as_widget()`. AJAX-модалки получают существующие
серверные partial-шаблоны с React-корнями. Старые контроллеры подключаются к
отрендеренному содержимому; отправка форм остаётся у обработчика модалки.

## Жизненный цикл общих окон

`ModalChrome` владеет шапкой общей модалки. `VCModalLifecycle` в modal.js связывает
GET/POST с поколением окна; `VCReactMount(root)` синхронно монтирует корни перед
контроллерами AJAX-форм и мягкой навигации. Backdrop/body остаются стабильными
для событий QR и partial-ответов. План снятия оставшихся адаптеров: [finalization-plan](../documentation/react/finalization-plan.md).
