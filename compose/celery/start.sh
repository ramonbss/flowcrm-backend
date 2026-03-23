#!/bin/bash
# Celery worker: no collectstatic, no migrate.
# The backend container owns those one-time setup steps.
set -o errexit
set -o pipefail
set -o nounset

echo "==> Starting Celery worker..."
exec celery -A config worker \
    --loglevel=info \
    --concurrency=4 \
    --prefetch-multiplier=1 \
    --task-events # -E enables task events so Flower can monitor this worker in real time.
                    # Without -E, Flower shows workers as "Unknown" and can't track task states.