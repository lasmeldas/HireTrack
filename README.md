<div align="center">

# 🚀 HireTrack

### Job Application Tracker REST API

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Django](https://img.shields.io/badge/Django-4.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://djangoproject.com)
[![DRF](https://img.shields.io/badge/DRF-3.14-red?style=for-the-badge)](https://django-rest-framework.org)
[![JWT](https://img.shields.io/badge/Auth-JWT-000000?style=for-the-badge&logo=json-web-tokens)](https://django-rest-framework-simplejwt.readthedocs.io)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Live Demo](https://img.shields.io/badge/Live%20API-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://hiretrack-api-five.vercel.app)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

*A production-grade REST API for tracking job applications, managing interview pipelines, and analysing your job search funnel — built with Django REST Framework, JWT authentication, OpenAPI docs, Docker, and CI/CD.*

[🌐 Live Swagger API](https://hiretrack-api-five.vercel.app) · [API Docs](#-api-documentation) · [Quick Start](#-quick-start) · [Architecture](#-architecture) · [Testing](#-testing)

</div>

---

## 🎯 Why HireTrack?

Job searching is chaotic — dozens of applications, multiple interview rounds, different deadlines. **HireTrack** brings order with:

- 📋 **Full CRUD** for applications, companies, and interview rounds
- 🔐 **JWT Auth** with registration, login, logout, token refresh, password change
- 📊 **Analytics Dashboard** — funnel conversion rates, weekly trends, salary analysis, referral impact, tag cloud
- 🔍 **Advanced Filtering** — multi-status, date ranges, salary ranges, full-text search
- 📄 **OpenAPI 3.0** — auto-generated Swagger UI + ReDoc
- 🐳 **Docker Compose** — one command to run API + PostgreSQL
- 🧪 **40+ Tests** — pytest + factory-boy with 85%+ coverage
- ⚡ **CI Pipeline** — GitHub Actions runs tests on every push

---

## ✨ Features

| Module | Highlights |
|--------|-----------|
| **Auth** | Register, Login (JWT), Logout (token blacklist), Profile CRUD, Change Password |
| **Applications** | Create/update/delete, Quick status transitions, Duplicate, Tags, Excitement rating |
| **Interview Rounds** | Nested under applications — track round type, interviewer, outcome, questions asked |
| **Companies** | CRUD with industry/size/rating, Favourite toggle, Linked to applications |
| **Analytics** | Dashboard summary, Funnel chart data, Weekly/Monthly timeline, Source analysis, Referral ROI, Tag cloud |

### Application Status Flow

```
SAVED ──► APPLIED ──► SCREENING ──► INTERVIEW ──► OFFER ──► ACCEPTED
                                       │                       │
                                       ▼                       ▼
                                   REJECTED              WITHDRAWN
                                       │
                                       ▼
                                    GHOSTED
```

---

## 🏗️ Architecture

```
HireTrack/
├── hiretrack/
│   ├── core/              # Settings, URLs, pagination, WSGI
│   ├── accounts/          # Custom User model, JWT auth views
│   ├── applications/      # Application + InterviewRound models, views, filters
│   ├── companies/         # Company model with CRUD and favourites
│   └── analytics/         # Dashboard, funnel, timeline, insights views
├── tests/
│   ├── factories.py       # factory-boy model factories
│   ├── accounts/          # Auth & profile tests
│   ├── applications/      # CRUD, status, interview, filter tests
│   └── analytics/         # Analytics endpoint tests
├── docs/
│   └── api-reference.md   # Full API endpoint reference
├── Dockerfile
├── docker-compose.yml     # API + PostgreSQL
├── .github/workflows/
│   └── ci.yml             # Test + lint on Python 3.10 & 3.11
└── manage.py
```

**Tech Stack:**
```
Django 4.2 · Django REST Framework 3.14 · SimpleJWT · drf-spectacular
PostgreSQL · Docker · GitHub Actions · pytest · factory-boy
```

---

## 🚀 Quick Start

### Option 1: Docker (recommended)

```bash
git clone https://github.com/lasmeldas/HireTrack.git
cd HireTrack
docker compose up -d
```

API is live at **http://localhost:8000/api/v1/docs/** 🎉

### Option 2: Local development

```bash
# Clone & set up
git clone https://github.com/lasmeldas/HireTrack.git
cd HireTrack
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install deps
pip install -r requirements.txt -r requirements-dev.txt

# Configure
cp .env.example .env

# Database (uses SQLite by default)
python manage.py migrate
python manage.py createsuperuser

# Run
python manage.py runserver
```

Browse **http://localhost:8000/api/v1/docs/** for Swagger UI.

---

## 📖 API Documentation

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/register/` | POST | Create account |
| `/api/v1/auth/login/` | POST | Get JWT tokens |
| `/api/v1/auth/logout/` | POST | Blacklist refresh token |
| `/api/v1/auth/token/refresh/` | POST | Refresh access token |
| `/api/v1/auth/profile/` | GET/PATCH | View/update profile |
| `/api/v1/auth/change-password/` | PUT | Change password |
| `/api/v1/applications/` | GET/POST | List/create applications |
| `/api/v1/applications/{id}/` | GET/PUT/PATCH/DELETE | CRUD single app |
| `/api/v1/applications/{id}/status/` | PATCH | Quick status update |
| `/api/v1/applications/{id}/interviews/` | GET/POST | List/add interview rounds |
| `/api/v1/applications/{id}/duplicate/` | POST | Duplicate application |
| `/api/v1/companies/` | GET/POST | List/create companies |
| `/api/v1/companies/{id}/toggle-favourite/` | POST | Toggle favourite |
| `/api/v1/analytics/summary/` | GET | Dashboard metrics |
| `/api/v1/analytics/funnel/` | GET | Conversion funnel |
| `/api/v1/analytics/timeline/` | GET | Weekly/monthly trends |
| `/api/v1/analytics/insights/` | GET | Sources, salary, tags |

> 📄 Full reference with curl examples: [docs/api-reference.md](docs/api-reference.md)

### Quick Example

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"Str0ngP@ss!","password_confirm":"Str0ngP@ss!"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Str0ngP@ss!"}' | jq -r .access)

# Create application
curl -X POST http://localhost:8000/api/v1/applications/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "job_title": "Senior Backend Engineer",
    "company_name": "Google",
    "status": "applied",
    "work_mode": "hybrid",
    "salary_min": 150000,
    "salary_max": 200000,
    "tags": "python,distributed-systems,senior",
    "excitement_level": 5
  }'

# Get dashboard analytics
curl http://localhost:8000/api/v1/analytics/summary/ \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=hiretrack --cov-report=term-missing

# Specific module
pytest tests/applications/ -v
```

**Test Coverage**: 40+ tests covering auth flows, CRUD operations, status transitions, filtering, validation, data isolation, and analytics.

---

## 🔐 Security

- JWT access tokens (1h) + refresh tokens (7d) with rotation and blacklisting
- Password validation (Django built-in: min length, common password check, numeric check)
- Per-user data isolation — users can only access their own applications/companies
- Rate limiting: 100 req/hr anonymous, 1000 req/hr authenticated
- CORS configured for frontend origins

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Write tests for your changes
4. Run the test suite: `pytest tests/ -v`
5. Submit a PR with a clear description

---

## 👨‍💻 Author

**Beamlak Tarekegn Muleta**
Computer Science & Engineering Student @ ASTU
📧 tarekegnbamlak@gmail.com · 🐙 [github.com/lasmeldas](https://github.com/lasmeldas)

---

## 📜 License

[MIT License](LICENSE) — free to use, modify, and distribute with attribution.
