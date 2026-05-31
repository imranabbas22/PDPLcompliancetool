# PDPL Compliance Tool - Production Dockerfile
FROM python:3.11-slim as builder

# Build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ReportLab dependencies (for PDF generation)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 libpangoft2-1.0-0 libffi-dev && \
    rm -rf /var/lib/apt/lists/*

# Production image
FROM python:3.11-slim

# Security: run as non-root
RUN groupadd -r pdpl && useradd -r -g pdpl -d /app -s /sbin/nologin pdpl

# Runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 libpango-1.0-0 libpangoft2-1.0-0 curl && \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Copy application
COPY . .

# Create required directories
RUN mkdir -p /app/media /app/staticfiles /var/log/pdpl && \
    chown -R pdpl:pdpl /app /var/log/pdpl

# Collect static files
ENV DJANGO_SETTINGS_MODULE=config.settings.production
RUN python manage.py collectstatic --noinput

# Security hardening
RUN chmod -R 755 /app && \
    chmod -R 775 /app/media /var/log/pdpl

USER pdpl

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-"]
