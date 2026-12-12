#!/bin/sh
# Start command for Railway.
set -e

python manage.py migrate --noinput
python manage.py seed_roles

# Optional demo data and admin account.
if [ "$SEED_DEMO_DATA" = "true" ]; then
    python manage.py seed_demo
fi
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
    python manage.py createsuperuser --noinput || true
fi

# Celery runs in the same container to save Railway resources.
celery -A warehouse worker --beat --loglevel=info --concurrency=1 &

exec gunicorn warehouse.wsgi:application --bind "[::]:${PORT:-8000}" --workers 2
