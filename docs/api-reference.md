# HireTrack API Reference

## Base URL

```
http://localhost:8000/api/v1/
```

Interactive docs: `http://localhost:8000/api/v1/docs/` (Swagger UI)

---

## Authentication

All endpoints (except register & login) require a JWT Bearer token.

### Register
```bash
POST /api/v1/auth/register/
{
  "email": "beamlak@example.com",
  "username": "beamlak",
  "first_name": "Beamlak",
  "last_name": "Muleta",
  "password": "Str0ngP@ss!",
  "password_confirm": "Str0ngP@ss!"
}
```

### Login
```bash
POST /api/v1/auth/login/
{
  "email": "beamlak@example.com",
  "password": "Str0ngP@ss!"
}
# Returns: { "access": "...", "refresh": "...", "user": {...} }
```

### Refresh Token
```bash
POST /api/v1/auth/token/refresh/
{ "refresh": "your-refresh-token" }
```

### Logout (blacklist refresh token)
```bash
POST /api/v1/auth/logout/
Authorization: Bearer <access-token>
{ "refresh": "your-refresh-token" }
```

---

## Applications

### List applications
```bash
GET /api/v1/applications/
Authorization: Bearer <token>

# Query params:
# ?status=applied,interview     (multi-select)
# ?job_type=full_time
# ?work_mode=remote
# ?referral=true
# ?applied_after=2026-01-01
# ?search=python
# ?ordering=-applied_date
# ?page=2&page_size=10
```

### Create application
```bash
POST /api/v1/applications/
{
  "job_title": "Senior Backend Engineer",
  "company": 1,
  "status": "applied",
  "job_type": "full_time",
  "work_mode": "remote",
  "applied_date": "2026-11-01",
  "salary_min": 90000,
  "salary_max": 140000,
  "tags": "python,django,senior",
  "source": "LinkedIn",
  "excitement_level": 5,
  "referral": true
}
```

### Quick status update
```bash
PATCH /api/v1/applications/{id}/status/
{ "status": "interview" }
```

### Add interview round
```bash
POST /api/v1/applications/{id}/interviews/
{
  "round_type": "technical",
  "round_number": 1,
  "interviewer": "Jane Smith",
  "duration_min": 60,
  "notes": "System design focus"
}
```

### Duplicate application
```bash
POST /api/v1/applications/{id}/duplicate/
```

---

## Companies

### CRUD
```bash
GET    /api/v1/companies/
POST   /api/v1/companies/
GET    /api/v1/companies/{id}/
PATCH  /api/v1/companies/{id}/
DELETE /api/v1/companies/{id}/

# Filtering: ?name=google&industry=tech&size=large&is_favourite=true
```

### Toggle favourite
```bash
POST /api/v1/companies/{id}/toggle-favourite/
```

---

## Analytics

### Dashboard summary
```bash
GET /api/v1/analytics/summary/
# → total_applications, status_breakdown, response_rate, upcoming follow-ups
```

### Funnel & conversion rates
```bash
GET /api/v1/analytics/funnel/
# → applied → screening → interview → offer → accepted (with %)
```

### Application timeline
```bash
GET /api/v1/analytics/timeline/?granularity=week&days=90
```

### Insights
```bash
GET /api/v1/analytics/insights/
# → top sources, industries, salary analysis, referral impact, tag cloud
```
