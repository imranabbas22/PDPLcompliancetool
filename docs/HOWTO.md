# PDPL Compliance Tool - Complete How-To Guide

## Table of Contents

1. [What Is This?](#1-what-is-this)
2. [Where Is the Project?](#2-where-is-the-project)
3. [Quick Start (Development)](#3-quick-start-development)
4. [Production Deployment](#4-production-deployment)
5. [First-Time Setup Walkthrough](#5-first-time-setup-walkthrough)
6. [Using the Application](#6-using-the-application)
7. [Configuration Reference](#7-configuration-reference)
8. [Managing Your Company Parameters](#8-managing-your-company-parameters)
9. [PDPL Compliance Workflows](#9-pdpl-compliance-workflows)
10. [API Reference](#10-api-reference)
11. [Customization & Extending](#11-customization--extending)
12. [Troubleshooting](#12-troubleshooting)
13. [Security Notes](#13-security-notes)
14. [Backup & Maintenance](#14-backup--maintenance)

---

## 1. What Is This?

A production-grade web application that guides any UAE organization through compliance with the **UAE Personal Data Protection Law (PDPL)** — Federal Decree-Law No. 45 of 2021.

### What It Does

- **Adapts to your company** — You enter your parameters (size, sector, data types, etc.) and the tool generates a tailored compliance roadmap
- **Tracks compliance status** against 24 PDPL articles with automated gap analysis
- **Manages Data Subject Access Requests (DSARs)** with 30-day PDPL deadlines
- **Records data breaches** with 72-hour authority notification tracking
- **Stores consent records** with withdrawal support
- **Generates policy documents** from PDPL-compliant templates
- **Runs self-assessments** with article-by-article scoring
- **Maintains audit trails** for accountability
- **Exports PDF compliance reports**

### Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.1 + Django REST Framework |
| Database | PostgreSQL (production) / SQLite (development) |
| Cache/Queue | Redis + Celery |
| Frontend | Bootstrap 5, vanilla JS |
| WSGI Server | Gunicorn |
| Reverse Proxy | Nginx |
| Containerization | Docker + Docker Compose |
| OS | Linux (production) / any (development) |

---

## 2. Where Is the Project?

The complete project lives at:

```
C:\Users\Duty Manager\pdpl-compliance-tool\
```

### Directory Layout

```
pdpl-compliance-tool/
|-- manage.py                    # Django management commands
|-- requirements.txt             # Python dependencies
|-- Dockerfile                   # Production Docker image
|-- docker-compose.yml           # Production orchestration
|-- .env.example                 # Environment variable template
|
|-- config/
|   |-- __init__.py              # Loads Celery
|   |-- urls.py                  # Root URL configuration
|   |-- wsgi.py                  # WSGI entry point
|   |-- asgi.py                  # ASGI entry point
|   |-- celery.py                # Celery configuration
|   |-- settings/
|       |-- __init__.py
|       |-- base.py              # Shared settings (security, DB, apps)
|       |-- development.py       # Dev overrides (DEBUG=True, SQLite)
|       |-- production.py        # Prod overrides (logging, SSL)
|
|-- app/
|   |-- core/                    # Company model, onboarding, dashboard, auth
|   |   |-- models.py            # Company, User, DataProcessingActivity, PDPLComplianceRequirement
|   |   |-- views.py             # DashboardView, CompanyOnboardingView, CompanySettingsView
|   |   |-- urls.py              # /dashboard/* URLs
|   |   |-- auth_urls.py         # /auth/* URLs (login, logout, register)
|   |   |-- forms.py             # Onboarding wizard forms, registration
|   |   |-- admin.py             # Admin panel configuration
|   |   |-- middleware.py        # AuditLogMiddleware, RateLimitMiddleware
|   |   |-- context_processors.py
|   |   |-- registration_view.py # Company admin registration
|   |   |-- management/
|   |       |-- commands/
|   |           |-- seed_pdpl_requirements.py  # Loads 24 PDPL articles
|   |
|   |-- compliance/              # Gap analysis, assessments, tasks, scoring
|   |   |-- models.py            # ComplianceAssessment, AssessmentFinding, ComplianceTask
|   |   |-- views.py             # Overview, GapAnalysis, Task management
|   |   |-- utils.py             # calculate_compliance_score(), generate_gap_analysis()
|   |   |-- urls.py              # /compliance/* URLs
|   |
|   |-- dsar/                    # Data Subject Access Requests, breaches, consent
|   |   |-- models.py            # DataSubjectRequest, ConsentRecord, DataBreachRecord
|   |   |-- views.py             # DSAR lifecycle, breach tracking, consent management
|   |   |-- urls.py              # /dsar/* URLs
|   |
|   |-- policies/                # Policy documents, templates, third-party processors
|   |   |-- models.py            # PolicyDocument, PolicyTemplate, ThirdPartyProcessor
|   |   |-- views.py             # Policy CRUD, template-to-document generation
|   |   |-- urls.py              # /policies/* URLs
|   |
|   |-- assessments/             # Self-assessment questionnaires
|   |   |-- models.py            # AssessmentQuestion, SelfAssessment, AssessmentAnswer
|   |   |-- views.py             # Assessment creation, answering, results
|   |   |-- urls.py              # /assessments/* URLs
|   |
|   |-- audit/                   # Audit trail, evidence, retention schedules
|   |   |-- models.py            # AuditLog, EvidenceItem, AuditSchedule, DataRetentionSchedule
|   |   |-- views.js             # Log browsing, evidence management
|   |   |-- urls.py              # /audit/* URLs
|   |
|   |-- common/                  # Shared: API, notifications, health check
|       |-- models.py            # Notification, ActivityLog, SystemConfiguration
|       |-- api_views.py         # REST API viewsets
|       |-- api_serializers.py   # DRF serializers
|       |-- api_urls.py          # /api/* endpoints
|       |-- health.py            # /health/ endpoint
|
|-- app/templates/               # HTML templates (Bootstrap 5)
|   |-- layout/base.html         # Main layout with nav bar
|   |-- layout/pagination.html   # Reusable pagination
|   |-- dashboard/               # Dashboard, onboarding, settings
|   |-- compliance/              # Overview, gap analysis, tasks
|   |-- dsar/                    # DSAR list/detail/form, breach, consent
|   |-- policies/                # Policy dashboard
|   |-- assessments/             # Assessment dashboard
|   |-- auth/                    # Login, register
|   |-- audit/                   # Audit log list
|
|-- app/static/
|   |-- css/pdpl.css             # Custom styles
|   |-- js/pdpl.js               # Frontend interactivity
|
|-- scripts/
|   |-- setup.sh                 # Development environment setup
|   |-- deploy.sh                # Production deployment
|
|-- deploy/
|   |-- nginx/nginx.conf         # Nginx reverse proxy config
|   |-- gunicorn/gunicorn.conf.py # Gunicorn config
|
|-- docs/
    |-- README.md                # Project overview
```

---

## 3. Quick Start (Development)

### Prerequisites

- Python 3.11+
- pip or uv package manager
- Git (optional)

### Step-by-Step

```bash
# 1. Navigate to the project
cd "C:\Users\Duty Manager\pdpl-compliance-tool"

# 2. Copy the environment template
cp .env.example .env

# 3. Edit .env in any text editor - at minimum set:
#    SECRET_KEY=change-this-to-a-random-string
#    DATABASE_URL=sqlite:///./db.sqlite3   # for local dev

# 4. Run the automated setup script
bash scripts/setup.sh
```

The setup script will:
- Create a Python virtual environment (`venv/`)
- Install all dependencies from `requirements.txt`
- Run Django database migrations
- Optionally create an admin superuser

### Manual Setup (if you prefer)

```bash
cd "C:\Users\Duty Manager\pdpl-compliance-tool"

# Create virtual environment
python -m venv venv
source venv/Scripts/activate     # Windows
# source venv/bin/activate       # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Set environment
set DJANGO_SETTINGS_MODULE=config.settings.development   # Windows
# export DJANGO_SETTINGS_MODULE=config.settings.development  # Linux/Mac

# Run migrations
python manage.py migrate

# Seed PDPL requirements (24 articles)
python manage.py seed_pdpl_requirements

# Create admin user
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

### Access the Application

| URL | Description |
|-----|-------------|
| http://localhost:8000/ | Redirects to dashboard |
| http://localhost:8000/auth/login/ | Login page |
| http://localhost:8000/auth/register/ | Register your company |
| http://localhost:8000/admin/ | Django admin panel |
| http://localhost:8000/health/ | Health check endpoint |

---

## 4. Production Deployment

### Architecture

```
Internet --> Nginx (443/80) --> Gunicorn (8000) --> Django
                                            --> PostgreSQL (5432)
                                            --> Redis (6379)
                                           --> Celery Workers
                                           --> Celery Beat (scheduler)
```

### Prerequisites

- Docker 24+
- Docker Compose 2.x
- A server with a public IP or domain
- SSL certificate (Let's Encrypt recommended)

### Step 1: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with production values:

```env
# Django
SECRET_KEY=<generate-a-64-char-random-string>
DEBUG=False
ALLOWED_HOSTS=your-domain.ae,www.your-domain.ae

# Database
DATABASE_URL=postgresql://pdpl:<strong-password>@db:5432/pdpl_db

# Redis
REDIS_URL=redis://:<redis-password>@redis:6379/0

# Email
EMAIL_HOST=mail.your-domain.ae
EMAIL_PORT=587
EMAIL_HOST_USER=noreply@your-domain.ae
EMAIL_HOST_PASSWORD=<email-password>

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

### Step 2: Deploy

```bash
bash scripts/deploy.sh
```

This will:
1. Build the Docker image
2. Start all services (web, celery-worker, celery-beat, db, redis)
3. Run database migrations
4. Load PDPL seed data
5. Collect static files

### Step 3: SSL with Let's Encrypt

```bash
# Inside the nginx container or on the host:
certbot --nginx -d your-domain.ae -d www.your-domain.ae

# Then uncomment the HTTPS server block in deploy/nginx/nginx.conf
# and reload nginx:
docker exec pdpl-nginx nginx -s reload
```

### Step 4: Verify

```bash
curl https://your-domain.ae/health/
# Should return: {"status": "healthy", "checks": {"database": "ok", "cache": "ok"}}
```

### Docker Commands Reference

```bash
# View running containers
docker-compose ps

# View logs
docker-compose logs -f web
docker-compose logs -f celery-worker
docker-compose logs -f nginx

# Run migrations manually
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Seed PDPL data
docker-compose exec web python manage.py seed_pdpl_requirements

# Shell into the web container
docker-compose exec web bash

# Restart a service
docker-compose restart web

# Full rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

---

## 5. First-Time Setup Walkthrough

After accessing the application for the first time:

### Step 1: Register Your Company

1. Go to `/auth/register/`
2. Enter admin username, email, and password
3. Enter company name
4. Click "Create Account & Continue"

### Step 2: Onboarding Wizard (4 Steps)

**Step 1 — Basic Information:**
- Company name, trade license number
- Emirate (Abu Dhabi, Dubai, Sharjah, etc.)
- Business sector (Technology, Healthcare, Financial, etc.)
- Company size (Micro/Small/Medium/Large)
- Employee count, annual turnover

**Step 2 — Data Processing Scope:**
- Do you process personal data? (Yes/No)
- Do you process sensitive data? (biometric, health, financial, children's, etc.)
- Who are your data subjects? (employees, customers, visitors, patients, etc.)
- Estimated number of data subjects
- Do you transfer data across borders? If so, which countries?

**Step 3 — Current Compliance Measures:**
- Do you have a privacy policy?
- Do you have data processing agreements (DPAs)?
- Do you have a consent management mechanism?
- Do you have a data breach response plan?
- Do you have a data retention policy?
- Have you appointed a DPO?

**Step 4 — Review & Confirm:**
- Review all entered information
- Check the confirmation box
- Click "Complete Setup"

The tool will then:
- Create your company profile
- Generate initial compliance status records for all applicable PDPL requirements
- Redirect you to the dashboard

### Step 3: Explore Your Dashboard

Your dashboard will now show:
- **Compliance Score** — Overall PDPL readiness percentage
- **Risk Level** — Critical / High / Medium / Low
- **Pending Tasks** — Action items derived from your gap analysis
- **Open DSARs** — Active data subject requests
- **Compliance by Category** — Progress across all PDPL articles
- **Upcoming Deadlines** — Assessments, reviews, registrations
- **Recent Activity** — Latest actions in the system

---

## 6. Using the Application

### 6.1 Compliance Overview

**URL:** `/compliance/`

Shows your compliance status for each PDPL article. For each requirement you can see:
- Article number and title
- Current status (Compliant / In Progress / Non-Compliant / Not Started)
- Evidence notes
- Due date
- Link to detail view with guidance

**Updating a Requirement Status:**
1. Click "View" on any requirement
2. Read the implementation guidance and checklist
3. Add evidence notes
4. Upload supporting documents
5. Set the appropriate status

### 6.2 Gap Analysis

**URL:** `/compliance/gap-analysis/`

Automatically compares your company's parameters against all PDPL requirements and identifies gaps such as:
- No privacy policy published
- DPO not appointed (when mandatory)
- No data breach response plan
- Cross-border transfers without legal mechanism
- Sensitive data processing without completed DPIA
- Missing lawful basis documentation

Each gap shows:
- Priority level (Critical / High / Medium / Low)
- Current state description
- Specific recommendation to remediate

### 6.3 Self-Assessments

**URL:** `/assessments/`

1. Click "New Assessment"
2. Give it a title and description
3. Answer questions organized by PDPL article category
4. Attach evidence where required
5. Submit to get a scored result with recommendations

### 6.4 DSAR Management

**URL:** `/dsar/`

**Creating a DSAR:**
1. Click "New Request"
2. Select request type (Access / Correction / Deletion / Portability / Objection / Restriction / Consent Withdrawal)
3. Enter requester details
4. The system auto-calculates the 30-day deadline (PDPL Art. 17)

**Processing a DSAR:**
1. Open the request from the list
2. Verify the requester's identity
3. Log all communications
4. Update status as it progresses: Received -> Acknowledged -> In Review -> Fulfilled/Rejected
5. Add response notes

**Overdue Alerts:**
The dashboard highlights overdue DSARs in red. The system tracks:
- Days remaining until the 30-day deadline
- Whether the 72-hour breach notification deadline has passed

### 6.5 Data Breach Recording

**URL:** `/dsar/breaches/create/`

1. Click "Report Breach"
2. Enter breach details: title, description, date discovered, type, severity
3. The system auto-calculates the 72-hour notification deadline (PDPL Art. 9)
4. Record containment actions, affected data categories, estimated records
5. Track whether the UAE Data Office was notified
6. Track whether data subjects were notified

### 6.6 Policy Documents

**URL:** `/policies/`

**Creating a Policy from Template:**
1. Go to "Templates" tab
2. Select a template (Privacy Policy, Data Retention Policy, Cookie Policy, etc.)
3. The system pre-fills with PDPL-compliant content and your company details
4. Customize as needed
5. Submit for approval

**Managing Third-Party Processors:**
1. Go to "Third-Party Processors" tab
2. Add each processor with contact details
3. Record whether a Data Processing Agreement (DPA) is signed
4. Track audit dates and risk level

### 6.7 Consent Records

**URL:** `/dsar/consent/`

1. Add consent records for data subjects
2. Track consent type, purpose, method, and date
3. Record withdrawal with date and method
4. All consent records are linked to processing activities

### 6.8 Audit Logs

**URL:** `/audit/logs/`

Every action in the system is logged with:
- Timestamp
- User who performed the action
- Action type (create / update / delete / view / export / login / logout)
- Entity affected (model name and ID)
- Old and new values (for updates)
- IP address
- Severity level

### 6.9 Exporting Reports

**URL:** `/compliance/export-report/`

Generates a PDF compliance report containing:
- Company name and generation date
- Overall compliance score and risk level
- Complete status table for all PDPL requirements
- Exportable for management review or regulatory submission

---

## 7. Configuration Reference

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Yes | — | Django secret key (min 50 chars, random) |
| `DEBUG` | No | False | Set True for development only |
| `ALLOWED_HOSTS` | Yes | localhost | Comma-separated hostnames/IPs |
| `DATABASE_URL` | Yes | sqlite:///db.sqlite3 | Database connection string |
| `REDIS_URL` | No | redis://localhost:6379/0 | Redis connection string |
| `EMAIL_HOST` | Yes | — | SMTP server hostname |
| `EMAIL_PORT` | No | 587 | SMTP port |
| `EMAIL_HOST_USER` | Yes | — | SMTP username |
| `EMAIL_HOST_PASSWORD` | Yes | — | SMTP password |
| `SECURE_SSL_REDIRECT` | No | False | Redirect HTTP to HTTPS |
| `SESSION_COOKIE_SECURE` | No | False | Secure session cookies |
| `CSRF_COOKIE_SECURE` | No | False | Secure CSRF cookies |
| `DATA_RETENTION_DAYS` | No | 365 | Default data retention period |
| `AUDIT_LOG_ENABLED` | No | True | Enable audit logging |
| `RATE_LIMIT_PER_MINUTE` | No | 60 | API rate limit |

### Database URL Format

```
postgresql://username:password@host:port/database_name
mysql://username:password@host:port/database_name
sqlite:///path/to/db.sqlite3
```

---

## 8. Managing Your Company Parameters

The entire tool adapts based on your company parameters. To update them:

1. Go to `/dashboard/settings/` (or click your company name in the nav bar > Company Settings)
2. Four tabs of settings:

### Basic Info Tab
- Company name, trade license number
- Year established, website
- Emirate and free zone
- Company size category
- Industry sector

### Data Scope Tab
- Whether you process personal/sensitive data
- Specific sensitive data types (biometric, health, financial, children's, etc.)
- Data subject categories (employees, customers, vendors, etc.)
- Estimated number of data subjects
- Cross-border transfer countries

### Compliance Tab
- Privacy policy status
- Data processing agreements
- Consent management mechanism
- Breach response plan
- Data retention policy

### DPO Tab
- DPO appointment status
- DPO name, email, phone
- Internal or external DPO

### How Parameters Affect the Tool

| Parameter | Effect |
|-----------|--------|
| `processes_sensitive_data = True` | Triggers mandatory DPO requirement, DPIA requirements, enhanced security checklist |
| `cross_border_transfer = True` | Activates Art. 23 cross-border transfer requirements, transfer mechanism tracking |
| `company_size = large` | May trigger additional reporting obligations |
| `sector = healthcare/financial` | Triggers mandatory DPO requirement, sector-specific guidance |
| `estimated_data_subjects >= 100000` | Triggers mandatory DPO requirement |
| `data_subject_types includes children` | Activates enhanced children's data protections (Art. 17) |

---

## 9. PDPL Compliance Workflows

### Workflow 1: Initial Compliance Setup

```
1. Register company --> 2. Complete onboarding wizard
       --> 3. Review dashboard gaps --> 4. Prioritize critical items
       --> 5. Create compliance tasks --> 6. Assign to team members
       --> 7. Upload evidence --> 8. Update requirement statuses
       --> 9. Re-run gap analysis --> 10. Export report
```

### Workflow 2: Handling a Data Subject Request

```
1. Receive request (email/phone/walk-in)
       --> 2. Log in DSAR module (auto-sets 30-day deadline)
       --> 3. Verify requester identity
       --> 4. Acknowledge receipt within reasonable time
       --> 5. Gather and review requested data
       --> 6. Log all communications
       --> 7. Fulfill or reject (with legal basis for rejection)
       --> 8. Update status to Fulfilled/Rejected
```

### Workflow 3: Data Breach Response

```
1. Detect/security incident reported
       --> 2. Log in Data Breach module (auto-sets 72-hour deadline)
       --> 3. Assess severity and scope
       --> 4. Take containment actions
       --> 5. Notify UAE Data Office within 72 hours (if applicable)
       --> 6. Notify affected data subjects (if high risk)
       --> 7. Document remediation steps
       --> 8. Lessons learned and policy updates
       --> 9. Close breach record
```

### Workflow 4: Ongoing Compliance Maintenance

```
1. Monthly: Review dashboard for changes
       --> 2. Quarterly: Run new self-assessment
       --> 3. Semi-annually: Review and update policies
       --> 4. Annually: Full compliance audit
       --> 5. Whenever processing changes: Update ROPA entries
       --> 6. Whenever parameters change: Update company settings
```

---

## 10. API Reference

The REST API is available at `/api/`.

### Authentication

Session-based (via login) or token-based.

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/company/` | GET | Get company details |
| `/api/company/` | PUT/PATCH | Update company parameters |
| `/api/compliance-status/` | GET | List all compliance statuses |
| `/api/compliance-status/<id>/` | GET/PUT | View/update specific requirement status |
| `/api/dsar/` | GET/POST | List/create DSARs |
| `/api/dsar/<id>/` | GET/PUT | View/update specific DSAR |
| `/api/dashboard/stats/` | GET | Dashboard statistics |
| `/api/pdpl/articles/` | GET | List all PDPL articles/requirements |
| `/health/` | GET | Health check |

### Example API Calls

```bash
# Get dashboard stats
curl -b cookies.txt http://localhost:8000/api/dashboard/stats/

# Update compliance status
curl -X PATCH -b cookies.txt \
  -H "Content-Type: application/json" \
  -d '{"status": "compliant", "evidence": "Privacy policy published"}' \
  http://localhost:8000/api/compliance-status/<uuid>/
```

---

## 11. Customization & Extending

### Adding New PDPL Requirements

Edit `app/core/management/commands/seed_pdpl_requirements.py` and add entries to the `REQUIREMENTS` list, then:

```bash
python manage.py seed_pdpl_requirements
```

### Changing the Compliance Scoring Algorithm

Edit `app/compliance/utils.py` → `calculate_compliance_score()` function.

### Adding New Policy Templates

Edit `app/policies/models.py` and create templates via the admin panel at `/admin/policies/policytemplate/`.

### Custom Branding

Upload your company logo in Company Settings. The primary color can be customized via the `primary_color` hex field.

### Adding New Sectors or Emirates

Edit the choice tuples in `app/core/models.py` → `Company` model:
- `SECTOR_CHOICES`
- `COMPANY_SIZE_CHOICES`
- Emirate choices in the `emirate` field

---

## 12. Troubleshooting

### Common Issues

**"No module named 'django'"**
→ Activate your virtual environment: `source venv/bin/activate` or `venv\Scripts\activate`

**Migrations fail**
→ Delete `db.sqlite3`, run `python manage.py makemigrations`, then `python manage.py migrate`

**"SECRET_KEY not set"**
→ Copy `.env.example` to `.env` and set a SECRET_KEY

**Docker containers won't start**
→ Check `docker-compose logs` for errors
→ Ensure ports 80, 443, 5432, 6379 are not in use
→ Verify `.env` file exists and is valid

**Static files not loading in production**
→ Run: `docker-compose exec web python manage.py collectstatic --noinput`

**ImportError after pulling updates**
→ Rebuild: `docker-compose build --no-cache`

**Celery tasks not running**
→ Check: `docker-compose logs celery-worker`
→ Verify Redis is running: `docker-compose logs redis`

### Getting Help

1. Check the Django admin panel at `/admin/` for data inspection
2. Review logs: `docker-compose logs -f web`
3. Check health endpoint: `/health/`

---

## 13. Security Notes

### Non-Negotiable Security Rules

1. **Never commit `.env`** — It contains secrets. Already in `.gitignore` equivalent.
2. **Change the default SECRET_KEY** — Generate a new one for each deployment.
3. **Always use HTTPS in production** — Set `SECURE_SSL_REDIRECT=True`.
4. **Keep dependencies updated** — Run `pip list --outdated` regularly.
5. **Never run with DEBUG=True in production** — It exposes sensitive data.
6. **Use a strong database password** — Minimum 16 characters, random.
7. **Back up your database** — See Backup & Maintenance section.

### Security Features Built In

- CSRF tokens on every form
- Password hashing (Django default: PBKDF2, upgrade to Argon2)
- Rate limiting middleware (60 req/min default)
- XSS protection via template auto-escaping
- SQL injection prevention via Django ORM
- Clickjacking protection (X-Frame-Options: DENY)
- Content Security Policy headers
- HSTS (HTTP Strict Transport Security)
- Secure session cookies (Secure, HttpOnly flags)
- Non-root Docker container

---

## 14. Backup & Maintenance

### Database Backup

```bash
# Docker (PostgreSQL)
docker exec pdpl-db pg_dump -U pdpl pdpl_db > backup_$(date +%Y%m%d).sql

# Restore
cat backup_20260101.sql | docker exec -i pdpl-db psql -U pdpl pdpl_db
```

### Media Files Backup

```bash
docker run --rm -v pdpl_media_data:/data -v $(pwd):/backup alpine tar czf /backup/media_backup_$(date +%Y%m%d).tar.gz /data
```

### Recommended Maintenance Schedule

| Task | Frequency |
|------|-----------|
| Database backup | Daily |
| Media files backup | Weekly |
| Review audit logs | Weekly |
| Run gap analysis | Monthly |
| Update PDPL requirements (if law changes) | As needed |
| Review and rotate SECRET_KEY | Annually |
| Update dependencies | Monthly |
| Full compliance audit | Annually |
| Review user access | Quarterly |
| Clean old audit logs | Annually |

### Updating the Application

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Run any new migrations
docker-compose exec web python manage.py migrate
```

---

*This tool provides guidance for PDPL compliance and does not constitute legal advice. Always consult qualified legal counsel for your organization's specific compliance needs.*

*UAE Federal Decree-Law No. 45 of 2021 on the Protection of Personal Data (PDPL).*
*Executive Regulations issued by the UAE Data Office.*
