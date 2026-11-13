#!/usr/bin/env bash
# Обновление прода до свежего origin/main (вызывается из .github/workflows/deploy.yml
# и вручную). Идемпотентен: при первом запуске клонирует репо и ставит systemd/nginx.
# База (db.sqlite3) и .env лежат в PROJECT_DIR и в git не входят — reset их не трогает.
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/vc_platform}"
REPO="${REPO:-https://github.com/Willi-Wonkaa/vc_platform.git}"
BRANCH="${BRANCH:-main}"

retry() {
  local n=1 delay=5
  until "$@"; do
    [ $n -ge 5 ] && { echo "Не удалось: $*" >&2; return 1; }
    echo "Попытка $n не удалась ($*), повтор через ${delay}s" >&2
    sleep $delay; n=$((n+1)); delay=$((delay+5))
  done
}

if [ ! -d "$PROJECT_DIR/.git" ]; then
  retry git clone --branch "$BRANCH" "$REPO" "$PROJECT_DIR"
fi
cd "$PROJECT_DIR"
retry git fetch origin "$BRANCH"
git reset --hard "origin/$BRANCH"

# Технический бот: сообщить о неудачном деплое (если код ещё способен это сделать).
ops_fail() {
  [ -x .venv/bin/python ] && .venv/bin/python manage.py ops_notify deploy fail "$(git rev-parse --short HEAD 2>/dev/null)" "строка $1 server_update.sh" >/dev/null 2>&1 || true
}
trap 'ops_fail $LINENO' ERR

if [ ! -f .env ]; then
  echo "Нет $PROJECT_DIR/.env — создайте по образцу .env.example (DEBUG=False)." >&2
  exit 1
fi

[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install -q -r requirements.txt

.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py migrate --database=archive --noinput  # архив удалённых аккаунтов
.venv/bin/python manage.py collectstatic --noinput -v 0
.venv/bin/python manage.py check --deploy --fail-level ERROR

install -m 644 deploy/linux/vc-platform.service deploy/linux/vc-bot.service deploy/linux/vc-ops-bot.service /etc/systemd/system/
# Конфиг nginx кладём только при первой установке: certbot --nginx дописывает в него HTTPS.
[ -f /etc/nginx/sites-available/vc-platform ] || install -m 644 deploy/linux/nginx-vc-platform.conf /etc/nginx/sites-available/vc-platform
ln -sf /etc/nginx/sites-available/vc-platform /etc/nginx/sites-enabled/vc-platform
rm -f /etc/nginx/sites-enabled/default
systemctl daemon-reload
systemctl enable -q vc-platform vc-bot nginx
systemctl restart vc-platform vc-bot
# Технический бот — только если задан его токен.
if grep -q '^OPS_BOT_TOKEN=.\+' .env; then
  systemctl enable -q vc-ops-bot && systemctl restart vc-ops-bot
else
  systemctl disable -q --now vc-ops-bot 2>/dev/null || true
fi
nginx -t -q && systemctl reload nginx

for i in $(seq 1 30); do
  if curl -fs -o /dev/null -H 'Host: localhost' http://127.0.0.1:8000/healthz/; then
    echo "Деплой $(git rev-parse --short HEAD) успешен"
    .venv/bin/python manage.py ops_notify deploy ok "$(git rev-parse --short HEAD)" "$(git log -1 --pretty=%s)" || true
    exit 0
  fi
  sleep 2
done
echo "Сайт не ответил на /healthz/" >&2
.venv/bin/python manage.py ops_notify deploy fail "$(git rev-parse --short HEAD)" "сайт не ответил на /healthz/" || true
journalctl -u vc-platform -n 50 --no-pager >&2
exit 1
