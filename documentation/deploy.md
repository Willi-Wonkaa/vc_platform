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

## Telegram Mini App (REQ-BOT-005)

На сервере (`.env`, затем перезапуск сайта и бота — `server_update.sh` делает это сам):

- `WEBAPP_URL=https://abstract-willing-rhino.ruweb.place` (без слэша; только https — иначе кнопки нет);
- `COOKIE_SECURE=True` (вместе с https `WEBAPP_URL` даёт `SameSite=None; Secure` для cookie внутри iframe Telegram Web/Desktop);
- `CSRF_TRUSTED_ORIGINS` содержит этот https-адрес; `SECURE_SSL_REDIRECT` — по желанию.

nginx: не добавлять собственные `X-Frame-Options` / `Content-Security-Policy` (`add_header ... always`) для сайта —
Django сам отдаёт `frame-ancestors` для `/webapp/` и сессий Mini App; проксировать `X-Forwarded-Proto https`.

BotFather: `/mybots` → бот → Bot Settings → Menu Button → Configure menu button → URL
`https://abstract-willing-rhino.ruweb.place/webapp/` (резерв; сам бот при старте тоже ставит кнопку меню
через `setChatMenuButton`). Опционально `/newapp` — Main Mini App с тем же URL (для ссылок `t.me/<bot>/app`).
Проверка: `curl -sI https://<домен>/webapp/` — есть `Content-Security-Policy: frame-ancestors ...`, нет `X-Frame-Options`.
