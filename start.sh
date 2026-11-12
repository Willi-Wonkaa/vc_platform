#!/usr/bin/env bash
# Локальный запуск на Linux/macOS — аналог start-windows.ps1.
#   ./start.sh              сайт (runserver) на 127.0.0.1:8000
#   ./start.sh --with-bot   сайт + Telegram-бот
#   ./start.sh --bot-only   только бот
# Прод на сервере — deploy/linux (systemd: runall --gunicorn).
set -euo pipefail
cd "$(dirname "$0")"
PORT="${PORT:-8000}"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/python -m pip install -q -r requirements.txt
fi
[ -f .env ] || { cp .env.example .env; echo "Создан .env из .env.example — проверьте значения."; }
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput -v 0
case "${1:-}" in
  --with-bot) exec .venv/bin/python manage.py runall "127.0.0.1:$PORT" ;;
  --bot-only) exec .venv/bin/python manage.py runall --no-web ;;
  *)          exec .venv/bin/python manage.py runall "127.0.0.1:$PORT" --web-only ;;
esac
