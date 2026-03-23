#!/bin/bash
# Beat is a SINGLETON — only one instance must ever run.
# Scaling this service to >1 replica causes duplicate scheduled tasks.
# DatabaseScheduler stores the schedule in PostgreSQL (managed by django-celery-beat).
set -o errexit
set -o pipefail
set -o nounset

echo "==> Starting Celery Beat scheduler..."
exec celery -A config beat \
    --loglevel=info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler