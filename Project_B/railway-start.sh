#!/bin/sh
# Start command for Railway (see railway.json).
set -e

python manage.py migrate --noinput
python manage.py seed_roles

# Optional: demo books / stock and an admin account from Railway variables.
if [ "$SEED_DEMO_DATA" = "true" ]; then
    python manage.py seed_demo
fi
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
    python manage.py createsuperuser --noinput || true
fi

# Celery worker with the beat scheduler runs in the same container
# to keep the Railway bill small (no separate worker service).
celery -A warehouse worker --beat --loglevel=info --concurrency=1 &

exec gunicorn warehouse.wsgi:application --bind "[::]:${PORT:-8000}" --workers 2
