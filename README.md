# Pharmacy IS

**Lecture:** Monday, 16:00-19:00

**Group:** 13, Pharmacy IS

**Team:** 13

**Project:** Pharmacy IS

[English](README.md) · [Русский](README.ru.md) · [Қазақша](README.kk.md)

| Student ID | GitHub username | My contribution |
|---|---|---|
| 24B032127 | [Mukhammed006](https://github.com/Mukhammed006) | Assigned area: data and database. Individual commit evidence is pending. |
| 24B030052 | [Code-stlr](https://github.com/Code-stlr) | Requirements and coordination; application foundation, dispensing, branches, Neon integration and documentation. [GitHub](https://github.com/Code-stlr/Pharmacy_IS/commit/1da9bd2) |
| 24B032135 | [DamirKaj](https://github.com/DamirKaj) | Search-provider whitelist and stock-request interface prototype. [GitHub](https://github.com/Code-stlr/Pharmacy_IS/commit/3745dfc) |
| 24B031678 | [Baiyrov](https://github.com/Baiyrov) | Patient allergies, stock overview, login lockout and theme switching. [GitHub](https://github.com/Code-stlr/Pharmacy_IS/commit/7dd71be) |
| 24B031730 | [dxesz](https://github.com/dxesz) | RBAC browser scenarios, test-session reuse and result analysis. [GitHub](https://github.com/Code-stlr/Pharmacy_IS/commit/4062d9e) |

## What the system does

Pharmacy IS is a university web application for a pharmacy with multiple branches. Pharmacists manage patients, prescriptions and branch inventory. Patients see their own records. Administrators manage users, roles, branches and reference data.

Dispensing checks the patient, prescription, batch dates and available quantity before recording the operation and reducing stock in one database transaction. Shared patient records support cross-branch fills. The interface is available in English, Kazakh and Russian.

The project uses fictional data. It is an educational prototype, not a clinical system.

## Demo components

| Required component | Status | What to demonstrate |
|---|---|---|
| Five or more functions | Works | Patients, medication catalog, batch inventory, prescriptions, Rx/OTC dispensing, history and profile. [Code](src/backend/pharmacy/services.py) |
| Multiple languages | Works | Switch English, Kazakh and Russian labels and application messages. [Dictionaries](src/frontend/src/locales.ts) |
| Search | Works | Search patients, medications and prescriptions; filter patients by preferred branch. [API](src/backend/pharmacy/api.py) |
| Admin panel | Works | Users/roles, branches, reference data and protected deletion. [Code](src/backend/pharmacy/admin_api.py) |

These statuses describe the implemented demo scope. The stock-request screen is a prototype and does not transfer stock. Optional external metasearch requires provider keys. Email verification, Google sign-in and recovery require [Neon configuration](docs/neon-auth.md).

## Start locally

Install Git and Docker Desktop, then start Docker Desktop with Linux containers enabled. The first build needs internet access. Python, Node and PostgreSQL are included in the containers.

### 1. Get the project

```powershell
git clone https://github.com/Code-stlr/Pharmacy_IS.git
cd Pharmacy_IS
Copy-Item .env.example .env
notepad .env
```

### 2. Set your local configuration

In `.env`, replace the placeholder values for `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD` and `DEMO_PASSWORD` with private, strong values. `DEMO_PASSWORD` is the password for the three new local demo accounts below. Leave optional `PG*`, `COMPOSE_FILE` and `NEON_AUTH_URL` settings commented out for this setup. Local record search needs no API keys.

### 3. Start and load the demo

```powershell
docker compose up --build -d --wait
docker compose exec backend python manage.py seed_demo --full
docker compose exec backend python manage.py create_demo_users
```

### 4. Open the application

Go to [localhost:8081](http://localhost:8081). Use the password you set in `DEMO_PASSWORD`.

| Username | Role |
|---|---|
| `admin_demo` | Administrator |
| `pharmacist_demo` | Pharmacist |
| `patient_demo` | Patient |

Rerunning the seed preserves records, stock and existing passwords. Changing `.env` does not reset an existing account. `docker compose down` stops the application and keeps its database volume; adding `--volumes` erases that local database.

See the [step-by-step start guide](docs/getting-started.md) for restart commands, troubleshooting, development and tests. A fresh local setup uses Django authentication; the managed Neon setup is configured separately.

## Repository map

```text
src/backend/       Django API, models, migrations and backend tests
src/frontend/      React interface, translations and browser tests
seed/              Fictional seed data and dataset instructions
docs/              Requirements, analysis, diagrams and technical guides
reports/endterm/   Public Markdown group report
scripts/           Verification, migration and export utilities
.env.example       Configuration placeholders
AI_USAGE.md        AI tools, assisted work and verification
```

The stack uses React 19, TypeScript, Vite and Material UI; Django REST Framework and PostgreSQL; Docker Compose, Gunicorn and Nginx.

## Documentation

| Document | Contents |
|---|---|
| [Start guide](docs/getting-started.md) | First run, sign-in, restart, troubleshooting and tests |
| [Aim and objectives](docs/requirements.md) | Problem, scope and acceptance criteria |
| [Competitors and SWOT](docs/competitor-analysis.md) | Comparison, strengths, limits and opportunities |
| [Use-case diagram](docs/diagrams/use-cases.md) | Actors and implemented workflows |
| [ER diagrams](docs/diagrams/domain-erd.md) | Entities, keys and relationships |
| [Architecture](docs/architecture.md) | Components and application boundaries |
| [Application guide](docs/application.md) | Roles, workflows, APIs and development |
| [Neon setup](docs/neon-auth.md) | Managed database/authentication and migration record |
| [Seed data](seed/README.md) | Fictional dataset and safe reruns |
| [Group report](reports/endterm/GroupReport.md) | End-term project report |
| [AI usage](AI_USAGE.md) | Tools used, review and testing evidence |

## Contributing

Every member must commit from their own GitHub account. Use a feature branch, explain the change and link relevant evidence. Team role assignments do not replace individual commits. Disclose AI assistance in [AI_USAGE.md](AI_USAGE.md).

Keep `.env`, real passwords, API keys, database dumps and private reports out of Git. Previously published credentials remain in Git history until separately removed; use new credentials for deployments that need restricted access.
