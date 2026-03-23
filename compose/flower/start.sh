#!/bin/bash
# Flower connects to Redis directly — it does NOT need the worker to be up.
# Its job is to SHOW you when workers go down.
set -o errexit
set -o pipefail
set -o nounset

echo "==> Starting Flower monitoring dashboard..."
exec celery -A config flower \
    --port=5555