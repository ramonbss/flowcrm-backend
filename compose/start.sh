#!/bin/bash
# Backend role: collectstatic + migrate + gunicorn.
# Celery services must NOT do this — that was the original duplication bug.
set -o errexit
set -o pipefail
set -o nounset

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Running database migrations..."
python manage.py migrate

echo "==> Starting Gunicorn..."
exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 2