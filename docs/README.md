# PDPL Compliance Tool

A comprehensive, production-grade web application to help UAE organizations achieve and maintain compliance with the UAE Personal Data Protection Law (PDPL) - Federal Decree-Law No. 45 of 2021.

## Features

- **Company Onboarding Wizard** - Adaptive setup based on your organization's specific parameters
- **PDPL Compliance Dashboard** - Real-time compliance scoring and risk assessment
- **Gap Analysis Engine** - Automated identification of compliance gaps against PDPL articles
- **Data Subject Access Requests (DSAR)** - Full lifecycle management with 30-day deadline tracking (Art. 16-17)
- **Data Breach Management** - 72-hour notification tracking and response (Art. 9)
- **Consent Management** - Record, track, and withdraw consent (Art. 5-6)
- **Policy Document Manager** - Generate PDPL-compliant policies from templates
- **Self-Assessment Questionnaires** - PDPL article-by-article evaluation
- **Audit Trail** - Comprehensive activity logging for accountability (Art. 7)
- **Records of Processing (ROPA)** - Document all processing activities (Art. 12)
- **Third-Party Processor Management** - Track DPAs and processor compliance
- **Cross-Border Transfer Tracker** - Manage international data transfers (Art. 23)
- **PDF Report Export** - Generate compliance reports for stakeholders

## PDPL Coverage

The tool covers all major PDPL articles including:

| Article | Topic |
|---------|-------|
| Art. 5 | Lawful Basis & Consent |
| Art. 6 | Conditions for Processing |
| Art. 7 | Controller Accountability |
| Art. 8 | Data Protection by Design |
| Art. 9 | Data Breach Notification (72-hour rule) |
| Art. 10 | Data Security Measures |
| Art. 11 | Data Protection Officer |
| Art. 12 | Records of Processing Activities |
| Art. 13 | Storage Limitation |
| Art. 14 | Transparency & Privacy Notice |
| Art. 16-18 | Data Subject Rights (Access, Correction, Deletion) |
| Art. 19-21 | Additional Rights (Portability, Objection, Restriction) |
| Art. 23 | Cross-Border Data Transfers |
| Art. 26 | Data Protection Impact Assessment |
| Art. 28 | UAE Data Office Registration |
| Art. 24-27 | Enforcement & Penalties |

## Quick Start

### Development

```bash
# Clone and setup
cd pdpl-compliance-tool
cp .env.example .env
# Edit .env with your settings

# Run setup script
bash scripts/setup.sh

# Start development server
python manage.py runserver
```

### Production (Docker)

```bash
# Configure environment
cp .env.example .env
# Edit .env with production settings

# Deploy
bash scripts/deploy.sh
```

## Architecture

- **Backend:** Django 5.1 + Django REST Framework
- **Database:** PostgreSQL (SQLite for development)
- **Cache/Queue:** Redis + Celery
- **Frontend:** Bootstrap 5 + custom CSS/JS
- **WSGI:** Gunicorn
- **Reverse Proxy:** Nginx
- **Containerization:** Docker + Docker Compose

## Security

- CSRF protection on all forms
- Content Security Policy headers
- HSTS enforcement
- Rate limiting middleware
- Password hashing (Argon2)
- Session security (secure cookies, HttpOnly)
- SQL injection prevention (Django ORM parameterized queries)
- XSS prevention (template auto-escaping)
- Clickjacking protection (X-Frame-Options)
- Non-root Docker container

## Company Parameters

The tool adapts to any company based on these configurable parameters:

- Company size and sector
- Emirates location
- Types of personal data processed
- Sensitive data categories
- Data subject types and count
- Cross-border data transfer status
- DPO appointment status
- Existing compliance measures
- Controller vs. Processor role
- Estimated data subject count

## License

This tool provides guidance only and does not constitute legal advice. Always consult with qualified legal counsel for PDPL compliance matters.

Built for the UAE business community.
