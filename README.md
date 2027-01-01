# OnboardSafe DSS

OnboardSafe DSS is a full-stack demonstration of a risk decision support system. It provides a FastAPI/PostgreSQL backend, a React web interface, and a Flutter mobile application for reviewing simulated applications.

> This repository contains demo and simulated data. It is not a production fraud-detection or compliance system.

## Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Features](#features)
- [Requirements](#requirements)
- [Environment Configuration](#environment-configuration)
- [Docker Quick Start](#docker-quick-start)
- [Local Development](#local-development)
- [Mobile Development](#mobile-development)
- [Demo Accounts](#demo-accounts)
- [API Reference](#api-reference)
- [Commands](#commands)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Overview

The system uses a shared REST API for the web and mobile clients.

```text
React Web ──┐
            ├── REST / Server-Sent Events ── FastAPI ── PostgreSQL
Flutter App ─┘
```

- **Backend:** Python 3.12, FastAPI, SQLAlchemy, Pydantic Settings, PostgreSQL
- **Web:** React 18, TypeScript, Vite, React Router, Axios, ECharts
- **Mobile:** Flutter, Dart, HTTP, Flutter Secure Storage
- **Containers:** Docker Compose

At startup, the backend creates database tables and, when configured, seeds two demo users and a mock simulation run.

## System Architecture

| Component | Location | Port | Responsibility |
| --- | --- | --- | --- |
| PostgreSQL | Docker network or local host | `5432` | Persistent users, cases, decisions, simulations, and audit logs |
| FastAPI | `backend/` | `8000` | Authentication, authorization, API endpoints, SSE replay |
| React web client | `web/` | `5173` | Dashboard, case review, replay, thresholds, and fairness |
| Flutter app | `mobile/` | Platform-defined | Mobile login, dashboard, case review, and replay simulation |

Application endpoints are exposed below `/api/v1`.

## Project Structure

```text
dss-base/
├── .env.example              # Environment variable template
├── docker-compose.yml        # PostgreSQL, backend, and web services
├── apply_a03.py              # Development utility that writes A03 demo files
├── LICENSE.md                # MIT license
├── README.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py           # Application startup and demo seeding
│       ├── models.py         # SQLAlchemy models
│       ├── schemas.py        # Pydantic request/response schemas
│       ├── seed_a03.py       # A03 simulated application generator
│       ├── core/
│       │   ├── config.py     # Environment settings
│       │   ├── db.py         # SQLAlchemy engine and database session
│       │   └── security.py   # Password hashing and JWT/RBAC
│       └── api/
│           ├── auth.py
│           ├── cases.py
│           ├── fairness.py
│           └── simulations.py
├── web/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── Layout.tsx
│   │   ├── pages.tsx
│   │   ├── router.tsx
│   │   ├── api.ts
│   │   ├── Replay.tsx
│   │   └── Insights.tsx
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.ts
└── mobile/
    ├── lib/
    │   ├── main.dart
    │   ├── api.dart
    │   └── screens.dart
    ├── pubspec.yaml
    ├── android/
    ├── ios/
    └── test/
```

## Features

- JWT login and bearer-token authorization
- Two roles:
  - `analyst` can review cases and submit decisions
  - `admin` can submit decisions and approve pending decisions
- Case lifecycle: `OPEN` → `PENDING_APPROVAL` → `APPROVED`
- Admin users cannot approve their own decisions
- Decision reasons with 5–2,000 character validation
- Risk evidence and decision-note display
- Audit records for decisions, approvals, and run creation
- Server-sent event replay for simulation runs
- Threshold what-if controls and age-group fairness metrics
- Secure credential storage in Flutter

## Requirements

### Docker option

- Git
- Docker Desktop or Docker Engine with Docker Compose

### Local backend and web option

- Git
- Python 3.12 or later
- PostgreSQL 16 or compatible
- Node.js 22 or later

### Mobile option

- Flutter SDK
- Dart SDK provided by Flutter
- Android Studio or an emulator, or Xcode for iOS on macOS

## Environment Configuration

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

| Variable | Used by | Purpose |
| --- | --- | --- |
| `POSTGRES_PASSWORD` | Docker Compose and PostgreSQL | PostgreSQL database password |
| `DATABASE_URL` | Local backend | SQLAlchemy connection URL |
| `JWT_SECRET` | Backend | Signs and verifies JWT access tokens |
| `SEED_PASSWORD` | Backend startup | Shared password for demo users |

For Docker, the backend receives a database URL derived from `POSTGRES_PASSWORD`. For local development, set `DATABASE_URL` to your PostgreSQL instance.

Example local connection:

```text
postgresql+psycopg://dss:change-me@localhost:5432/dss
```

Generate a random secret with PowerShell:

```powershell
[guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
```

Do not commit `.env`. The web client supports `VITE_API_URL`; without it, it uses `http://localhost:8000/api/v1`.

## Docker Quick Start

From the repository root:

```powershell
docker compose up --build
```

Or run detached:

```powershell
docker compose up -d --build
```

Open:

| Service | Address |
| --- | --- |
| Web | http://localhost:5173 |
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

Other Compose commands:

```powershell
docker compose logs -f
docker compose stop
docker compose start
docker compose down
docker compose down -v
```

`docker compose down -v` deletes the PostgreSQL volume and all database data.

## Local Development

### Create PostgreSQL database

Execute as a PostgreSQL administrator:

```sql
CREATE USER dss WITH PASSWORD 'change-me';
CREATE DATABASE dss OWNER dss;
```

### Start the backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend creates its tables at startup through SQLAlchemy. Alembic migrations are not currently included.

### Start the web client

In another terminal:

```powershell
cd web
npm install
npm run dev
```

The web client normally becomes available at http://localhost:5173.

### Seed A03 demo cases

With the backend and database running:

```powershell
cd backend
.venv\Scripts\python -m app.seed_a03
```

Inside Docker:

```powershell
docker compose exec backend python -m app.seed_a03
```

The seeder creates or advances an `A03-DEMO` run and adds 60 simulated application cases.

## Mobile Development

Install dependencies:

```powershell
cd mobile
flutter pub get
```

Run on an emulator or connected device:

```powershell
flutter run
```

The default API URL is `http://10.0.2.2:8000/api/v1`, which is intended for the Android emulator.

For a physical device, use the computer's LAN IP:

```powershell
flutter run --dart-define=API_URL=http://<computer-ip>:8000/api/v1
```

The device must be able to reach the computer, and the computer firewall must allow inbound access to port `8000`.

Common mobile commands:

```powershell
flutter analyze
flutter test
flutter build apk
flutter build appbundle
```

The mobile replay screen currently uses a local mock timer. The web replay screen consumes the backend SSE endpoint.

## Demo Accounts

Users are seeded only when `SEED_PASSWORD` is set and the database contains no existing users.

| Email | Role | Password |
| --- | --- | --- |
| `admin@example.com` | `admin` | `SEED_PASSWORD` |
| `analyst@example.com` | `analyst` | `SEED_PASSWORD` |

Changing `SEED_PASSWORD` after users exist does not change their stored passwords. Reset the database or update the records to change demo credentials.

## API Reference

Base URL:

```text
/api/v1
```

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `POST` | `/auth/login` | Public | Exchange `username` and `password` form fields for a JWT |
| `GET` | `/auth/me` | Authenticated | Return the current user |
| `GET` | `/cases` | Authenticated | List cases; supports `?status=OPEN` and `?limit=50` |
| `GET` | `/cases/{case_id}` | Authenticated | Return case details and notes |
| `POST` | `/cases/{case_id}/decisions` | Analyst or admin | Submit `STANDARD`, `EXTRA_CHECK`, or `MANUAL_REVIEW` |
| `POST` | `/cases/{case_id}/approve` | Admin | Approve a pending decision |
| `GET` | `/simulations` | Authenticated | List simulation runs |
| `POST` | `/simulations` | Authenticated | Create a simulation run |
| `GET` | `/simulations/{run_id}/stream` | Authenticated | Stream mock replay events with SSE |
| `GET` | `/fairness?threshold=70` | Authenticated | Return simulated fairness metrics |

Example login:

```powershell
curl.exe -X POST "http://localhost:8000/api/v1/auth/login" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  --data-urlencode "username=admin@example.com" `
  --data-urlencode "password=<SEED_PASSWORD>"
```

## Commands

### Backend

```powershell
cd backend
.venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
.venv\Scripts\python -m app.seed_a03
```

### Web

```powershell
cd web
npm run dev
npm run build
```

The build command runs `tsc --noEmit` and creates a Vite production bundle.

### Mobile

```powershell
cd mobile
flutter pub get
flutter analyze
flutter test
flutter run
flutter build apk
```

### Docker

```powershell
docker compose up --build
docker compose logs -f
docker compose down
docker compose down -v
```

There is currently no automated backend test suite or web test suite in the repository.

## Troubleshooting

| Problem | Check |
| --- | --- |
| Web cannot connect to API | Confirm FastAPI is running and `VITE_API_URL` points to `/api/v1` |
| SQLAlchemy rejects `DATABASE_URL` | Use `postgresql+psycopg://` and verify host, port, credentials, and database name |
| Demo login fails | Confirm `SEED_PASSWORD` and reset users if it was changed after seeding |
| Android emulator cannot connect | Use `10.0.2.2` instead of `localhost` |
| Physical phone cannot connect | Use the computer LAN IP and allow port `8000` through the firewall |
| Docker data is stale | Run `docker compose down -v`, then start and seed again |
| Port `5173` is occupied | Stop the existing Vite process or start Vite with a new port |

For a production deployment, replace demo seeding and mock replay/fairness data, add database migrations, use HTTPS and secret management, and add rate limiting, refresh tokens, test coverage, and audit retention.

## License

This project is licensed under the MIT License. See [LICENSE.md](LICENSE.md).
