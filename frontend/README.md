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
Django. WhiteNoise добавляет версию файла. Если сборки нет или React не смог подключить
корень, остаётся прежняя разметка Django.

## Подключение экрана

Укажи корень `data-react-page` в шаблоне и зарегистрируй его в `src/main.jsx`.
В `blog/templatetags/react_pages.py` подключи сериализатор со списком разрешённых
полей. Передай данные через `json_script` и вложи прежний экран в `data-react-fallback`.
Для общей навигации несколько корней используют один `json_script` через
`data-react-props`. Сохрани ссылки и `data-*` контракты системы оформления, модалок и тура.

Переиспользуй `DataTable` для полных локальных наборов и `ServerTable` для списка
пользователей с серверным поиском, пагинацией и кешированием. `DjangoWidget` принимает
вывод отдельных `BoundField.as_widget()`. AJAX-модалки получают существующие
серверные partial-шаблоны с React-корнями. Старые контроллеры подключаются к
отрендеренному содержимому; отправка форм остаётся у обработчика модалки.
