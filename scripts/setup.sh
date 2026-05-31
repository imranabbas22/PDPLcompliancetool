#!/bin/bash
# PDPL Compliance Tool - Quick Start for Development
# Usage: ./scripts/setup.sh

set -euo pipefail

echo "=== PDPL Compliance Tool - Development Setup ==="

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env if not exists
if [ ! -f .env ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "Please edit .env with your configuration."
fi

# Run migrations
echo "Running migrations..."
export DJANGO_SETTINGS_MODULE=config.settings.development
python manage.py migrate

# Load seed data
echo "Loading PDPL requirements..."
python manage.py seed_pdpl_requirements 2>/dev/null || echo "Seed command not yet available. Run 'python manage.py seed_pdpl_requirements' after creating the command."

# Create superuser
echo "Create admin user? (y/n)"
read -r response
if [ "$response" = "y" ]; then
    python manage.py createsuperuser
fi

echo "=== Setup Complete ==="
echo "Run: python manage.py runserver"
echo "Access: http://localhost:8000"
