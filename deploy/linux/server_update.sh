#!/usr/bin/env bash
# Обновление прода до свежего origin/main (вызывается из .github/workflows/deploy.yml
# и вручную). Идемпотентен: при первом запуске клонирует репо и ставит systemd/nginx.
# База (db.sqlite3) и .env лежат в PROJECT_DIR и в git не входят — reset их не трогает.
#
# Бесшовный деплой (2026-11-13):
#   - прошлый выкаченный коммит хранится в .deployed_rev; по `git diff` между ним и новым
#     решаем, кого трогать: только сайт / только бот / только техбот / всех / никого (доки);
#   - сайт — мягкая перезагрузка gunicorn (SIGHUP: новые воркеры, старые дорабатывают
#     запросы), затем /healthz/ и прогрев страниц; только после этого — бот, потом техбот;
#   - сайт не поднялся — ботов не трогаем, техбот получает «деплой не удался».
#   Миграции должны быть совместимы с предыдущей версией кода (добавляем — удаляем
#   следующим релизом): несколько секунд старые воркеры работают на новой схеме.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/vc_platform}"
REPO="${REPO:-https://github.com/Willi-Wonkaa/vc_platform.git}"
BRANCH="${BRANCH:-main}"
FORCE_ALL="${FORCE_ALL:-0}"   # FORCE_ALL=1 — перезапустить всё, как раньше
# Тестовый стенд (2026-11-20): BOTS_ENABLED=0 в .env — основной бот и техбот не запускаются
# (у стенда своя БД; бот с боевым токеном перехватил бы апдейты прода и слал бы рассылки).

retry() {
  local n=1 delay=5
  until "$@"; do
    [ $n -ge 5 ] && { echo "Не удалось: $*" >&2; return 1; }
    echo "Попытка $n не удалась ($*), повтор через ${delay}s" >&2
    sleep $delay; n=$((n+1)); delay=$((delay+5))
  done
}

# Технический бот: сообщить о неудачном деплое (если код ещё способен это сделать).
ops_notify() {
  [ -x .venv/bin/python ] && .venv/bin/python manage.py ops_notify deploy "$@" >/dev/null 2>&1 || true
}
trap 'ops_notify fail "$(git rev-parse --short HEAD 2>/dev/null)" "строка $LINENO server_update.sh"' ERR

if [ ! -d "$PROJECT_DIR/.git" ]; then
  retry git clone --branch "$BRANCH" "$REPO" "$PROJECT_DIR"
fi
cd "$PROJECT_DIR"
retry git fetch origin "$BRANCH"
git reset --hard "origin/$BRANCH"
NEW=$(git rev-parse HEAD)
OLD=$(cat .deployed_rev 2>/dev/null || true)

if [ ! -f .env ]; then
  echo "Нет $PROJECT_DIR/.env — создайте по образцу .env.example (DEBUG=False)." >&2
  exit 1
fi
BOTS_ENABLED=$(grep -E '^BOTS_ENABLED=' .env | tail -1 | cut -d= -f2- | tr -d "\"' " || true)
if [ "$BOTS_ENABLED" = 0 ]; then echo "Стенд без ботов (BOTS_ENABLED=0)"; fi

# --- Mini App: адрес и cookie (2026-11-14) ---------------------------------------------
# Пустой WEBAPP_URL → в боте нет кнопки «Личный кабинет». Берём первый https-адрес из
# CSRF_TRUSTED_ORIGINS (без него сайт по HTTPS не принимает формы). Заданный руками не трогаем.
# Сайт внутри Telegram Desktop/Web живёт во фрейме — нужны Secure-cookie (SameSite=None,
# myproject/settings.py); старый COOKIE_SECURE=False (до выпуска SSL) включаем, только если
# nginx уже перенаправляет http → https.
ENV_CHANGED=0
env_get() { grep -E "^$1=" .env | tail -1 | cut -d= -f2- | tr -d "\"' " || true; }
if [ -z "$(env_get WEBAPP_URL)" ]; then
  origin=$(env_get CSRF_TRUSTED_ORIGINS | tr ',' '
' | grep -m1 '^https://' || true)
  if [ -n "$origin" ]; then
    sed -i '/^WEBAPP_URL=/d' .env && echo "WEBAPP_URL=${origin%/}" >> .env
    ENV_CHANGED=1
  else
    echo "Mini App: в CSRF_TRUSTED_ORIGINS нет https-адреса — WEBAPP_URL не задан" >&2
  fi
fi
if [ "$(env_get COOKIE_SECURE | tr 'A-Z' 'a-z')" = "false" ] && grep -qs 'return 301 https' /etc/nginx/sites-available/vc-platform; then
  sed -i 's/^COOKIE_SECURE=.*/COOKIE_SECURE=True/' .env
  ENV_CHANGED=1
fi
echo "Mini App: WEBAPP_URL=$(env_get WEBAPP_URL) COOKIE_SECURE=$(env_get COOKIE_SECURE) COOKIE_SAMESITE=$(env_get COOKIE_SAMESITE) .env_изменён=$ENV_CHANGED"

# --- Что изменилось -----------------------------------------------------------------
WEB=0; BOT=0; OPS=0; DEPS=0; UNITS=0
if [ -z "$OLD" ] || [ "$FORCE_ALL" = 1 ] || ! git cat-file -e "$OLD^{commit}" 2>/dev/null; then
  WEB=1; BOT=1; OPS=1; DEPS=1; UNITS=1
  echo "Полный деплой (нет прошлого коммита или FORCE_ALL)"
else
  while IFS= read -r path; do
    case "$path" in
      documentation/*|*.md|.github/*|.gitignore|.env.example|deploy/linux/*.js|docker-compose.yml|Dockerfile|*.ps1) ;;
      requirements.txt) DEPS=1; WEB=1; BOT=1; OPS=1 ;;
      deploy/linux/*.service|deploy/linux/*.timer) UNITS=1 ;;
      deploy/*) ;;
      blog/templates/*|blog/static/*|blog/views/*|blog/forms/*|blog/templatetags/*|blog/urls.py|blog/middleware.py) WEB=1 ;;
      blog/tests/*) ;;
      tg_bot/bot.py) BOT=1; OPS=1 ;;
      tg_bot/*) BOT=1 ;;
      ops_bot/*) OPS=1 ;;
      *) WEB=1; BOT=1; OPS=1 ;;   # общий код: модели, сервисы, data_base, настройки, миграции
    esac
  done < <(git diff --name-only "$OLD" "$NEW")
fi
echo "Изменения ${OLD:0:7}..${NEW:0:7}: сайт=$WEB бот=$BOT техбот=$OPS зависимости=$DEPS юниты=$UNITS"

[ -x .venv/bin/python ] || { python3 -m venv .venv; DEPS=1; }
if [ "$DEPS" = 1 ]; then
  .venv/bin/python -m pip install -q --upgrade pip
  .venv/bin/python -m pip install -q -r requirements.txt
fi

.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py migrate --database=archive --noinput  # архив удалённых аккаунтов
.venv/bin/python manage.py collectstatic --noinput -v 0           # старые хеш-файлы остаются
.venv/bin/python manage.py check --deploy --fail-level ERROR

# --- Юниты и nginx ------------------------------------------------------------------
RESTART_WEB=0
# .env поменялся — перечитать его должны и сайт, и бот (кнопка Mini App строится из WEBAPP_URL).
if [ "$ENV_CHANGED" = 1 ]; then RESTART_WEB=1; BOT=1; fi
if [ "$UNITS" = 1 ]; then
  for unit in vc-platform vc-bot vc-ops-bot; do
    if ! cmp -s "deploy/linux/$unit.service" "/etc/systemd/system/$unit.service"; then
      install -m 644 "deploy/linux/$unit.service" /etc/systemd/system/
      case $unit in vc-platform) RESTART_WEB=1 ;; vc-bot) BOT=1 ;; vc-ops-bot) OPS=1 ;; esac
    fi
  done
  systemctl daemon-reload
fi
# Мониторинг портов прода (REQ-ADM-003): таймер — только там, где задан PORT_HEALTH_TARGET (стенд).
if grep -q '^PORT_HEALTH_TARGET=.\+' .env; then
  for unit in vc-port-health.service vc-port-health.timer; do
    cmp -s "deploy/linux/$unit" "/etc/systemd/system/$unit" || { install -m 644 "deploy/linux/$unit" /etc/systemd/system/; systemctl daemon-reload; }
  done
  systemctl enable -q --now vc-port-health.timer
else
  systemctl disable -q --now vc-port-health.timer 2>/dev/null || true
fi
# Конфиг nginx кладём только при первой установке: certbot --nginx дописывает в него HTTPS.
[ -f /etc/nginx/sites-available/vc-platform ] || install -m 644 deploy/linux/nginx-vc-platform.conf /etc/nginx/sites-available/vc-platform
ln -sf /etc/nginx/sites-available/vc-platform /etc/nginx/sites-enabled/vc-platform
rm -f /etc/nginx/sites-enabled/default
if [ "$BOTS_ENABLED" = 0 ]; then
  systemctl enable -q vc-platform nginx
  systemctl disable -q --now vc-bot vc-ops-bot 2>/dev/null || true
else
  systemctl enable -q vc-platform vc-bot nginx
fi
nginx -t -q && systemctl reload nginx

healthy() {
  for i in $(seq 1 30); do
    curl -fs -o /dev/null -H 'Host: localhost' http://127.0.0.1:8000/healthz/ && return 0
    sleep 1
  done
  return 1
}

# --- 1. Сайт: мягкая перезагрузка (или рестарт, если сменился сам юнит / он не запущен) --
if [ "$RESTART_WEB" = 1 ] || ! systemctl is-active -q vc-platform; then
  echo "Сайт: перезапуск"
  systemctl restart vc-platform
elif [ "$WEB" = 1 ]; then
  echo "Сайт: мягкая перезагрузка воркеров"
  systemctl reload vc-platform
  sleep 3   # новые воркеры поднимаются, старые дорабатывают
fi
if ! healthy; then
  echo "Сайт не ответил на /healthz/ — боты не трогаем" >&2
  journalctl -u vc-platform -n 50 --no-pager >&2
  ops_notify fail "$(git rev-parse --short HEAD)" "сайт не ответил на /healthz/"
  exit 1
fi
# Прогрев: первый запрос нового воркера медленный — пусть он достанется не человеку.
for page in / /public/events/ /login/ /register/; do
  curl -fs -o /dev/null -H 'Host: localhost' "http://127.0.0.1:8000$page" || true
done

# --- 2. Основной бот (Telegram держит апдейты, пока он перезапускается — ничего не теряется)
if [ "$BOTS_ENABLED" = 0 ]; then
  echo "Бот: выключен на этом сервере (BOTS_ENABLED=0)"
elif [ "$BOT" = 1 ] || ! systemctl is-active -q vc-bot; then
  echo "Бот: перезапуск"
  systemctl restart vc-bot
  sleep 5
  systemctl is-active -q vc-bot || { echo "vc-bot не поднялся" >&2; journalctl -u vc-bot -n 30 --no-pager >&2; }
fi

# --- 3. Технический бот — только если задан его токен ---------------------------------
if [ "$BOTS_ENABLED" != 0 ] && grep -q '^OPS_BOT_TOKEN=.\+' .env; then
  systemctl enable -q vc-ops-bot
  if [ "$OPS" = 1 ] || ! systemctl is-active -q vc-ops-bot; then
    echo "Техбот: перезапуск"
    systemctl restart vc-ops-bot
  fi
else
  systemctl disable -q --now vc-ops-bot 2>/dev/null || true
fi

echo "$NEW" > .deployed_rev
echo "Деплой $(git rev-parse --short HEAD) успешен"
SUMMARY="$(git log -1 --pretty=%s)"
[ "$WEB$BOT$OPS" = "000" ] && SUMMARY="$SUMMARY (без перезапусков: изменились только доки)"
ops_notify ok "$(git rev-parse --short HEAD)" "$SUMMARY"
exit 0
