# PDPL Compliance Tool

A comprehensive, production-grade Django web application to help UAE organizations achieve and maintain compliance with the **UAE Personal Data Protection Law (PDPL)** — Federal Decree-Law No. 45 of 2021.

## Features

- **Company Onboarding Wizard** — Adaptive setup based on your organization's parameters
- **Compliance Dashboard** — Real-time compliance scoring and risk assessment
- **Gap Analysis Engine** — Automated identification of compliance gaps against 24+ PDPL articles
- **DSAR Management** — Full lifecycle with 30-day deadline tracking (Art. 16-17)
- **Data Breach Management** — 72-hour notification tracking (Art. 9)
- **Consent Management** — Record, track, and withdraw consent (Art. 5-6)
- **Policy Document Manager** — Generate PDPL-compliant policies from templates
- **Self-Assessment Questionnaires** — Article-by-article evaluation
- **Audit Trail** — Comprehensive activity logging for accountability (Art. 7)
- **Records of Processing (ROPA)** — Document all processing activities (Art. 12)
- **Third-Party Processor Management** — Track DPAs and processor compliance
- **Cross-Border Transfer Tracker** — Manage international data transfers (Art. 23)
- **PDF Report Export** — Generate compliance reports for stakeholders

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.1 + Django REST Framework |
| Database | PostgreSQL (production) / SQLite (development) |
| Cache/Queue | Redis + Celery |
| Frontend | Bootstrap 5, vanilla JS |
| WSGI Server | Gunicorn |
| Reverse Proxy | Nginx |
| Containerization | Docker + Docker Compose |

## Quick Start

```bash
# Clone and setup
git clone https://github.com/imranabbas22/PDPLcompliancetool.git
cd PDPLcompliancetool
cp .env.example .env

# Development setup
bash scripts/setup.sh

# Start server
python manage.py runserver
```

See **[docs/HOWTO.md](docs/HOWTO.md)** for complete setup and deployment guide.

## Architecture

```
Internet → Nginx (443/80) → Gunicorn (8000) → Django
                                           → PostgreSQL (5432)
                                           → Redis (6379)
                                           → Celery Workers
                                           → Celery Beat
```

## License

This tool provides guidance only and does not constitute legal advice. Always consult with qualified legal counsel for PDPL compliance matters.

Built for the UAE business community.
