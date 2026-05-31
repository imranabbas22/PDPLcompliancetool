#!/bin/bash
# PDPL Compliance Tool - Production Deployment Script
# Usage: ./scripts/deploy.sh

set -euo pipefail

echo "=== PDPL Compliance Tool Deployment ==="

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "Docker is required but not installed."; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "Docker Compose is required but not installed."; exit 1; }

# Check .env exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found. Copy .env.example and configure it."
    exit 1
fi

# Build and start
echo "Building Docker images..."
docker-compose build --no-cache

echo "Running database migrations..."
docker-compose run --rm web python manage.py migrate

echo "Loading PDPL requirements seed data..."
docker-compose run --rm web python manage.py seed_pdpl_requirements

echo "Creating superuser (if needed)..."
docker-compose run --rm web python manage.py createsuperuser --noinput 2>/dev/null || true

echo "Collecting static files..."
docker-compose run --rm web python manage.py collectstatic --noinput

echo "Starting services..."
docker-compose up -d

echo "=== Deployment Complete ==="
echo "Access the application at http://localhost"
echo "Admin panel at http://localhost/admin/"
