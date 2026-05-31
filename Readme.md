# SkyPoint Healthcare Platform

A production-ready healthcare platform built for the SkyPoint DevOps assessment. The stack is a containerized React + FastAPI + PostgreSQL application with JWT auth, RBAC, PHI encryption at rest, audit logging, and HIPAA/HITRUST-aligned security controls.

---

## Architecture

```
┌──────────────────┐        ┌──────────────────┐        ┌──────────────────┐
│  React + Vite    │  HTTPS │  FastAPI (Python)│   SQL  │ PostgreSQL 16    │
│  Nginx (prod)    │ ─────▶ │  JWT • RBAC • PHI│ ─────▶ │ Encrypted volume │
│  Port 5173       │        │  Port 8000       │        │ Port 5432        │
└──────────────────┘        └──────────────────┘        └──────────────────┘
```

## Folder Structure

```
skypointAssignment/
├── docker-compose.yaml         # orchestrates postgres + backend + frontend
├── .gitignore
├── Readme.md
│
├── backend/
│   ├── Dockerfile              # python:3.12-slim, non-root, healthcheck
│   ├── .dockerignore
│   ├── .env.example
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/001_initial.py
│   ├── tests/
│   │   ├── conftest.py
│   │   └── test_auth.py
│   └── app/
│       ├── main.py             # FastAPI app, lifespan, middleware wiring
│       ├── core/
│       │   ├── config.py       # pydantic-settings
│       │   ├── security.py     # JWT + bcrypt + password policy
│       │   ├── encryption.py   # Fernet TypeDecorator for PHI at rest
│       │   ├── logging.py      # structured JSON logger
│       │   └── rbac.py         # Role enum + permission matrix
│       ├── db/
│       │   ├── session.py      # SQLAlchemy engine + SessionLocal + Base
│       │   ├── base.py         # model registry for Alembic
│       │   └── init_db.py      # seeds first admin
│       ├── models/             # User, Patient, HealthcareRecord, AuditLog
│       ├── schemas/            # Pydantic v2 schemas
│       ├── api/
│       │   ├── deps.py         # get_db, get_current_user, require_roles
│       │   └── v1/
│       │       ├── router.py
│       │       ├── auth.py
│       │       ├── users.py
│       │       ├── patients.py
│       │       ├── records.py
│       │       ├── audit.py
│       │       └── dashboard.py
│       ├── services/           # auth_service, audit_service
│       └── middleware/         # security_headers, request_id, audit
│
└── frontend/
    ├── Dockerfile              # multi-stage: node build → nginx serve
    ├── .dockerignore
    ├── nginx.conf              # secure headers, SPA fallback, /api proxy
    ├── .env.example
    ├── package.json
    ├── tsconfig.json / tsconfig.node.json
    ├── vite.config.ts
    ├── index.html
    ├── public/favicon.svg
    └── src/
        ├── main.tsx
        ├── App.tsx             # router + providers
        ├── vite-env.d.ts
        ├── api/                # client.ts, auth, patients, records, dashboard
        ├── context/AuthContext.tsx
        ├── components/         # Layout, ProtectedRoute, RoleGate
        ├── pages/              # Login, Dashboard, Patients, Records
        ├── types/index.ts
        └── styles/index.css
```

---

## Quick Start

### 1. Prerequisites

- Docker Desktop 4.x+
- (Optional) Node 20+ and Python 3.12+ for local dev outside Docker

### 2. Configure environment

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Generate the two required secrets and paste them into `backend/.env`:

```bash
# SECRET_KEY (JWT signing — 32+ chars)
python -c "import secrets; print(secrets.token_urlsafe(48))"

# PHI_ENCRYPTION_KEY (Fernet)
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 3. Launch the stack

```bash
docker compose up --build
```

When you see `Application startup complete`, the platform is ready.

| Service   | URL                            |
|-----------|--------------------------------|
| Frontend  | http://localhost:5173          |
| API       | http://localhost:8000          |
| API docs  | http://localhost:8000/api/v1/docs |
| Postgres  | localhost:5432                 |

The first admin is seeded from `.env`:

- Email: `admin@skypoint.local`
- Password: `Admin@12345`

(Change these in `backend/.env` before any non-development use.)

### 4. Smoke test

1. Sign in as the seeded admin.
2. Create a Doctor and a Nurse user (Admin → Users API).
3. Add a Patient.
4. Add a Healthcare Record against that Patient.
5. Sign in as the Nurse — confirm read-only access (no create buttons).
6. Sign in as the Doctor — confirm patient/record write access.
7. `GET /api/v1/audit` as Admin — every mutation is logged.
8. `curl -I http://localhost:8000/health` — secure headers present.

### 5. Run tests

```bash
docker compose exec backend pytest -q
```

---

## RBAC Matrix

| Resource     | Admin           | Doctor                 | Nurse              |
|--------------|-----------------|------------------------|--------------------|
| Users        | full CRUD       | —                      | —                  |
| Patients     | full CRUD       | read / create / update | read               |
| Records      | full CRUD       | read / create / update / delete | read      |
| Audit Logs   | read            | —                      | —                  |
| Dashboard    | full stats      | clinical stats         | clinical stats     |

Enforcement is performed in `app/api/deps.py::require_roles` and via `<RoleGate>` on the frontend (defense in depth — the server is authoritative).

---

## Security & Compliance Controls

| Control                          | Implementation                                                                  |
|----------------------------------|---------------------------------------------------------------------------------|
| **Authentication**               | JWT (HS256) access (30 min) + refresh (7 d); bcrypt hashed passwords            |
| **Password policy**              | 8+ chars, upper/lower/digit/symbol — enforced server-side                       |
| **Authorization (RBAC)**         | Role enum + `require_roles` dependency on every protected route                 |
| **PHI encryption at rest**       | Fernet via custom `EncryptedString` SQLAlchemy `TypeDecorator`                  |
| **TLS-in-transit**               | App emits HSTS; designed to sit behind a TLS-terminating load balancer          |
| **Audit logging**                | `AuditMiddleware` + explicit `record_event` on sensitive reads & auth attempts  |
| **Secure HTTP headers**          | CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, COOP, CORP |
| **Input validation**             | Pydantic v2 with `EmailStr`, regex on SSN/DOB, enum on roles & record types     |
| **CORS allowlist**               | Restricted to configured origins                                                |
| **Rate limiting**                | `slowapi` (200/min default; tighten on `/auth/login` in prod)                   |
| **Request correlation**          | `X-Request-ID` propagated through all logs and audit entries                    |
| **Container hardening**          | Non-root users in both backend and frontend images; minimal base images         |
| **Schema migrations**            | Alembic — versioned, reviewable, reversible                                     |
| **Secrets management**           | All secrets via env; nothing committed; `.env` ignored                          |
| **Least privilege DB user**      | Configurable via env; rotate `POSTGRES_PASSWORD` per environment                |
| **Data retention**               | `AUDIT_LOG_RETENTION_DAYS` (default 7 years, HIPAA aligned)                     |

### Known production hardening to-dos

These are intentionally deferred for assessment scope and documented for transparency:

- Move refresh tokens to `httpOnly; Secure; SameSite=Strict` cookies + CSRF tokens (currently in `sessionStorage` so the demo is self-contained).
- Use envelope encryption with a managed KMS (AWS KMS, GCP KMS, Azure Key Vault) instead of a static Fernet key.
- Enable Postgres TDE / disk-level encryption (`pgcrypto` + LUKS / cloud-managed encrypted volumes).
- Centralize audit logs to a tamper-evident sink (CloudWatch Logs with object-lock, or SIEM ingestion).
- WAF + bot management in front of the load balancer.
- mTLS between backend ↔ database.
- Automated dependency scanning (`pip-audit`, `npm audit`, Snyk) and image scanning (Trivy) in CI.

---

## Development (without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env  # populate SECRET_KEY + PHI_ENCRYPTION_KEY
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Vite proxies `/api` → `http://localhost:8000` automatically.

---

## API Surface (v1)

| Method | Path                         | Roles            |
|--------|------------------------------|------------------|
| POST   | `/api/v1/auth/login`         | public           |
| POST   | `/api/v1/auth/refresh`       | public           |
| GET    | `/api/v1/auth/me`            | any              |
| GET    | `/api/v1/users`              | admin            |
| POST   | `/api/v1/users`              | admin            |
| PATCH  | `/api/v1/users/{id}`         | admin            |
| DELETE | `/api/v1/users/{id}`         | admin            |
| GET    | `/api/v1/patients`           | admin/doctor/nurse |
| GET    | `/api/v1/patients/{id}`      | admin/doctor/nurse |
| POST   | `/api/v1/patients`           | admin/doctor    |
| PATCH  | `/api/v1/patients/{id}`      | admin/doctor    |
| DELETE | `/api/v1/patients/{id}`      | admin           |
| GET    | `/api/v1/records`            | admin/doctor/nurse |
| GET    | `/api/v1/records/{id}`       | admin/doctor/nurse |
| POST   | `/api/v1/records`            | admin/doctor    |
| PATCH  | `/api/v1/records/{id}`       | admin/doctor    |
| DELETE | `/api/v1/records/{id}`       | admin/doctor    |
| GET    | `/api/v1/audit`              | admin           |
| GET    | `/api/v1/dashboard/stats`    | any             |

Full interactive docs: http://localhost:8000/api/v1/docs

---

## License

Provided for the SkyPoint DevOps assessment evaluation. Not licensed for production clinical use without further compliance review.
