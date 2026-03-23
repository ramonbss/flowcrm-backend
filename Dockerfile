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

# Make the entrypoint script executable
RUN chmod +x entrypoint.sh

# Expose the port Gunicorn will listen on
EXPOSE 8000

# Set the entrypoint (runs migrations first)
ENTRYPOINT ["./entrypoint.sh"]

# Default command: run Gunicorn production server
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2"]
