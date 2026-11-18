# Деплой на прод (VPS)

> Прод: `/opt/vc_platform`, systemd-юниты `vc-platform` (сайт, gunicorn), `vc-bot`
> (основной бот, `runall --no-web`), `vc-ops-bot` (технический бот), nginx + certbot.
> Выкатка: зелёный CI на `main` → `.github/workflows/deploy.yml` → `deploy/linux/server_update.sh`
> (его же можно запустить руками на сервере). В `main` — только по команде пользователя.

## Бесшовный деплой (2026-11-13)

1. **Что изменилось.** Прошлый выкаченный коммит — в `/opt/vc_platform/.deployed_rev`.
   `git diff --name-only` между ним и новым решает, кого трогать:

   | Изменены | Перезапуск |
   |---|---|
   | `documentation/`, `*.md`, `.github/`, примеры | никого |
   | `blog/templates|static|views|forms|templatetags`, `blog/urls.py`, `blog/middleware.py` | только сайт |
   | `tg_bot/*` | только основной бот (`tg_bot/bot.py` — ещё и техбот) |
   | `ops_bot/*` | только техбот |
   | всё остальное (модели, сервисы, `data_base`, настройки, миграции), `requirements.txt` | все, по очереди |
   | `deploy/linux/*.service` | изменённый юнит переустанавливается и перезапускается |

   Нет `.deployed_rev` или `FORCE_ALL=1` — полный деплой.
2. **Сайт без простоя.** gunicorn запущен юнитом напрямую; `systemctl reload vc-platform`
   (SIGHUP) поднимает воркеров с новым кодом, старые дорабатывают начатые запросы
   (`--graceful-timeout 30`). Потом `/healthz/` и прогрев (`/`, `/public/events/`, `/login/`,
   `/register/`), чтобы медленный первый запрос нового воркера не достался человеку.
3. **По очереди:** сайт → проверка → основной бот → техбот. Сайт не ответил — боты не
   трогаются, техбот присылает «деплой не удался». Перезапуск бота — 2–3 с; апдейты
   Telegram в это время копятся у Telegram и не теряются.
4. **Статика** с хешем в имени (`ManifestStaticFilesStorage`), `collectstatic` без `--clear`
   — открытые у людей страницы не теряют старые CSS/JS.
5. **Миграции — совместимые назад:** сначала добавляем поля/таблицы, удаляем старое
   следующим релизом (пару секунд старые воркеры работают на новой схеме).
6. Зависимости ставятся, только если менялся `requirements.txt`.

Итог отбивается в технический бот (тема «Деплой»): коммит и сообщение; «без
перезапусков» — если менялись только доки.

## Вход по http и запасной https-порт (2026-11-18)

Симптом: у части сетей https на 443 до сервера не доходит (ответ сервера на установку соединения
теряется по пути), а порт 80 работает. Сервер при этом здоров.

- nginx (`/etc/nginx/sites-available/vc-platform`, правится на сервере, certbot его дополняет):
  https-блок слушает **443 и 8443** (`listen 8443 ssl;`), передаёт в Django `Host $http_host` (с портом —
  иначе на 8443 CSRF-проверка Origin даёт 403) и отдаёт `location = /port-probe` → 204 с
  `Access-Control-Allow-Origin: *`.
- Блок домена на **80** вместо 301 на https отдаёт страницу-переключатель
  `/var/www/vc-port-picker/index.html` (исходник — `deploy/linux/port-picker.html`): она параллельно
  проверяет `https://<домен>[:порт]/port-probe` и уводит на первый ответивший порт с тем же путём;
  последний удачный порт запоминается. `/.well-known/acme-challenge/` — для certbot.
- `.env`: `WEBAPP_URL=http://<домен>` — ссылки из бота идут через переключатель;
  `CSRF_TRUSTED_ORIGINS` содержит и `https://<домен>:8443`.
- Порты 53 и 587 браузеры не открывают (`ERR_UNSAFE_PORT`) — для сайта не годятся. Запасные порты,
  которые браузеры открывают: 8443, 2053, 2083, 9443 и т. п. — добавлять в `listen` и в список
  `ports` переключателя.
- Обновить переключатель: `scp deploy/linux/port-picker.html <сервер>:/var/www/vc-port-picker/index.html`.
- Откат: резервные копии `/root/vc-platform.nginx.bak-*` и `/root/vc.env.bak-*`.

## Telegram Mini App (REQ-BOT-005)

Mini App из бота убран (2026-11-18). Страница `/webapp/` на сайте осталась: Django сам отдаёт
`Content-Security-Policy: frame-ancestors` для `/webapp/`; nginx не должен добавлять свои
`X-Frame-Options` / `Content-Security-Policy`.

