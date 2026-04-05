# Zorvyn Finance Backend
A compact backend for finance dashboard data processing.

## Stack
- Flask
- SQLite
- SQLAlchemy
- Pydantic
- Pytest

## Scope
Implemented foundations for:
- user and role management
- financial record CRUD
- dashboard summary endpoints
- role-based access control
- validation and centralized error handling

## Assumptions
- Authentication is represented by lightweight `X-User-Id` and `X-User-Role` headers in the current scaffold.
- Admins manage users and financial records.
- Analysts and viewers are read-only for the initial implementation.
- SQLite is used for persistence to keep setup simple and predictable.

## Access Model
Headers required on protected routes:
- `X-User-Id`: the active user's ID
- `X-User-Role`: `viewer`, `analyst`, or `admin`

Role matrix:
- Viewer: dashboard summary only
- Analyst: read-only access to records and dashboard summary
- Admin: full access to users, records, and dashboard summary

## Structure
- `app/main.py` application entry point
- `app/db_models.py` SQLAlchemy tables
- `app/models.py` shared enums and in-memory style domain models
- `app/schemas.py` request and response schemas
- `app/core/security.py` role checks and active-user helpers
- `app/routers/` endpoint modules

## API Reference
### Health
- `GET /health` returns service status.

### Users
- `POST /users` creates a user. Admin only.
- `GET /users` lists users. Admin only.
- `PATCH /users/{user_id}` updates a user. Admin only.
- `POST /users/{user_id}/activate` activates a user. Admin only.
- `POST /users/{user_id}/deactivate` deactivates a user. Admin only.

### Records
- `POST /records` creates a financial record. Admin only.
- `GET /records` lists records with optional `start_date`, `end_date`, `category`, `record_type`, `limit`, and `offset` filters.
- `GET /records/{record_id}` fetches one record.
- `PATCH /records/{record_id}` updates a record. Admin only.
- `DELETE /records/{record_id}` soft-deletes a record. Admin only.

### Dashboard
- `GET /dashboard/summary` returns total income, total expenses, net balance, category totals, recent activity, weekly trends, and monthly trends.

## Example Request
```bash
curl -H "X-User-Id: <user-id>" -H "X-User-Role: admin" http://127.0.0.1:8000/dashboard/summary
```

## Run
1. Install dependencies from `requirements.txt`.
2. Start the app with Flask.

Example:
```bash
flask --app app.main run --debug
```

## Seed Data
Populate the database with sample users and finance records:
```bash
python seed_database.py
```

Seeded users:
- Admin ID: `00000000-0000-0000-0000-000000000001`
- Analyst ID: `00000000-0000-0000-0000-000000000002`
- Viewer ID: `00000000-0000-0000-0000-000000000003`

## Quick API Check
With the API server running, run these quick checks.

1. Health check
```bash
curl http://127.0.0.1:8000/health
```

2. Analyst can read records
```bash
curl -H "X-User-Id: 00000000-0000-0000-0000-000000000002" -H "X-User-Role: analyst" "http://127.0.0.1:8000/records?limit=10&offset=0"
```

3. Viewer cannot create records (expect 403)
```bash
curl -X POST -H "Content-Type: application/json" -H "X-User-Id: 00000000-0000-0000-0000-000000000003" -H "X-User-Role: viewer" -d '{"amount":250,"record_type":"expense","category":"tools","record_date":"2026-04-02","notes":"blocked"}' http://127.0.0.1:8000/records
```

4. Admin creates a record
```bash
curl -X POST -H "Content-Type: application/json" -H "X-User-Id: 00000000-0000-0000-0000-000000000001" -H "X-User-Role: admin" -d '{"amount":950,"record_type":"income","category":"consulting","record_date":"2026-04-02","notes":"new invoice"}' http://127.0.0.1:8000/records
```

5. Viewer reads dashboard summary
```bash
curl -H "X-User-Id: 00000000-0000-0000-0000-000000000003" -H "X-User-Role: viewer" http://127.0.0.1:8000/dashboard/summary
```
