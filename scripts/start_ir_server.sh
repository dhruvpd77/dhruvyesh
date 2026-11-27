#!/usr/bin/env sh
# Start IR ROTARY on an in-house server (Docker).
set -e
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example — edit SECRET_KEY and ALLOWED_HOSTS, then run again."
  exit 1
fi

if grep -q "replace-with-a-long-random-string" .env 2>/dev/null; then
  echo "Edit .env: set a real SECRET_KEY before starting."
  exit 1
fi

docker compose up --build -d
echo "Waiting for app..."
sleep 8
docker compose exec -T web python manage.py migrate --noinput
echo ""
echo "App is up. Create the first admin (if you have not already):"
echo "  docker compose exec web python manage.py createsuperuser"
echo ""
echo "Open http://SERVER-IP:${PORT:-8000}/"
