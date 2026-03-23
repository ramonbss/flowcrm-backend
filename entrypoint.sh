#!/bin/sh
# entrypoint.sh — runs on every backend / celery container start.
# 1. Wait briefly then run DB migrations (idempotent, safe to run every time).
# 2. Hand off to the CMD defined in the Dockerfile (gunicorn or celery worker).

set -e

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Starting application..."
exec "$@"
