#!/bin/bash
# Lean DB gate — ONLY waits for PostgreSQL to be reachable.
# No migrations, no collectstatic. Those belong in the start scripts.
set -o errexit
set -o pipefail
set -o nounset

python << END
import sys, time
import psycopg2

suggest_slow_after = 30
start = time.time()

while True:
    try:
        psycopg2.connect(
            dbname="${POSTGRES_DB}",
            user="${POSTGRES_USER}",
            password="${POSTGRES_PASSWORD}",
            host="${DB_HOST}",
            port="${DB_PORT}",
        )
        break
    except psycopg2.OperationalError:
        sys.stderr.write("==> Waiting for PostgreSQL...\n")
        if time.time() - start > suggest_slow_after:
            sys.stderr.write("==> This is taking longer than expected.\n")
    time.sleep(1)
END

>&2 echo "==> PostgreSQL is available."

# Hand off to whatever CMD was passed (start.sh, celery/start.sh, etc.)
exec "$@"