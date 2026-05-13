# =============================================
# backend/Dockerfile
# =============================================
# Uses a slim Python base image to keep the final image small.
FROM python:3.12-slim

# Set working directory inside the container
WORKDIR /app

# Best practice: set these env vars to avoid Python buffering
# and to prevent .pyc files being written to disk.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system-level dependencies needed by psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies FIRST (separate layer = faster rebuilds when only code changes)
COPY requirements/base.txt .
RUN pip install --no-cache-dir -r base.txt

# Copy the rest of the Django source code
COPY . .

# --- Security: Create a non-root user ---
# All installations above run as root (needed for pip, apt, etc.)
# It's needed to create a dedicated app user with no shell and no password
# and transfer ownership of the /app directory to it.
# It follows the Principle of Least Privilege (PoLP).
# Create non-root user, take ownership, and make ALL scripts executable
# Combined into one RUN layer to minimize image layers
RUN addgroup --system django \
    && adduser --system --ingroup django django \
    # Give the app user ownership over the working directory
    # so it can write migrations, staticfiles, logs, etc.
    && chown -R django:django /app \
    && find /app/compose -type f -name "*.sh" -exec chmod +x {} \;


# Make the entrypoint script executable
RUN chmod +x entrypoint.sh

# Drop to non-root user — all subsequent RUN, CMD, ENTRYPOINT run as 'django'
USER django

# Expose the port Gunicorn will listen on
EXPOSE 8000

# ENTRYPOINT = lean DB gate (always runs for every service)
ENTRYPOINT ["/app/compose/entrypoint.sh"]

# CMD = default role: backend. Overridden per-service in docker-compose.yml
CMD ["/app/compose/start.sh"]