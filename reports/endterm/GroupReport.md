# Pharmacy IS end-term group report

Lecture: Monday 16:00 - 19:00. Group 13: Pharmacy IS. Team 13: Pharmacy IS.

Repository: [Code-stlr/Pharmacy_IS](https://github.com/Code-stlr/Pharmacy_IS). Public. Source snapshot: `4062d9e`.

## 1. Team

| Student ID | Full name | GitHub username | Role |
|---|---|---|---|
| 24B032127 | Garifolla Mukhammed | Mukhammed006 | Data & Database |
| 24B030052 | Ehsan Bali | Code-stlr | Systems Analysis & Requirements |
| 24B032135 | Kaiyzhanov Damir | DamirKaj | Application & Development |
| 24B031678 | Baiyrov Yerassyl | Baiyrov | Architecture & Security |
| 24B031730 | Daulet Yerdos | dxesz | Testing, Analytics & Integration |

## 2. Project overview

### Problem and users

Pharmacy staff need to connect patient records, prescriptions and stock across branches. Separate records make it harder to check remaining prescription quantities and keep dispensing history consistent with inventory. Our users are pharmacists, administrators and patients viewing their own records; the project uses fictional data.

### Aim

Build a pharmacy web application in English, Kazakh and Russian that supports authorized patient, inventory and prescription workflows with consistent stock updates.

### Objectives

1. Provide Admin, Pharmacist and Patient access, including denial of unauthorized actions and access to other patients' records.
2. Maintain related PostgreSQL records with migrations, branch stock and reproducible fictional seed data.
3. Record prescriptions and Rx/OTC dispensing; reject invalid dates, excessive quantities, insufficient stock and configured allergy conflicts.
4. Support searchable records and an English, Kazakh and Russian interface.
5. Provide administrator controls and demonstrate the workflows with automated checks and a repeatable run procedure.

## 3. Analysis and design

### Competitors

| Competitor | What they do well | Limits of our review | Our approach |
|---|---|---|---|
| PrimeRx Cloud | Prescription/refill workflows, inventory and patient communication. | Our review did not establish EN/KZ/RU support or Kazakhstan-specific suitability. | Our open educational project focuses on explainable stock rules and a three-language interface. |
| Liberty PharmacyOne | Pharmacy workflows, ordering and patient engagement; chain-management tools. | Our review did not establish local language coverage or fit for a small university demonstration. | We use a smaller workflow with inspectable source, fictional seeds and explicit role/record access. |

Our comparison uses the project's official-source research dated 8 November 2026. These are advertised capabilities, not independent product tests. Prices and Kazakhstan availability were not verified.

Sources: [PrimeRx](https://lp.primerx.io/primerx-cloud), [Liberty PharmacyOne](https://libertysoftware.com/pharmacy/), [Liberty chains](https://libertysoftware.com/chain/).

### SWOT

| Area | Assessment |
|---|---|
| Strengths | Atomic dispensing, PostgreSQL constraints, branch stock and three interface languages. |
| Weaknesses | Educational scope; ingredient-keyword allergy checks are limited. No billing, insurance or clinical certification. |
| Opportunities | Demonstrate relational design and access rules using inspectable code and reproducible fictional data. |
| Threats | Managed authentication and external search depend on internet/services. Integration changes can affect the demonstration. |

### Use cases

![Use-case diagram](../../docs/diagrams/use-cases.png)

[Actors, flows and editable source](../../docs/diagrams/use-cases.md).

### ER diagram

![Core ER view](../../docs/diagrams/core-erd.png)

PK, FK and UK mark primary, foreign and unique keys. The two views describe the same application schema. Fields are selected for readability. PatientAllergy is Django's implicit join table; standard Django group/session tables and Neon's managed schema are omitted. NeonIdentity.subject is a logical provider mapping, not a database FK into Neon.

[Full domain and account ER diagrams](../../docs/diagrams/domain-erd.md).

## 4. Architecture and technologies

![Architecture](../../docs/diagrams/architecture.png)

Nginx serves the React build and proxies same-origin /api requests to Gunicorn/Django. Django validates inputs and applies roles and branch/record access before PostgreSQL transactions. The managed demo uses Neon Better Auth; Django checks JWTs and live sessions, then applies local pharmacy permissions. A fresh local Compose setup can run with legacy authentication and local PostgreSQL.

| Technology | Used for | Reason |
|---|---|---|
| React 19, TypeScript, Vite 7, Material UI | Responsive forms, navigation and admin screens. | Typed frontend with reusable interface components. |
| Django 5.2, Django REST Framework | API, validation, authorization and dispensing. | ORM, migrations and explicit server-side permissions. |
| PostgreSQL 17 locally; Neon PostgreSQL remotely | Related domain data, constraints and row locks. | Transactions protect stock and prescription balances. |
| Neon Better Auth; i18next | Managed identity/session flows; EN/KZ/RU dictionaries. | Email verification/recovery and a shared translated interface. |
| Docker Compose, Nginx, Gunicorn; pytest, Vitest, Playwright | Runtime packaging and automated checks. | Repeatable local startup and checks across API and browser. |

## 5. Demo components

| Component | Status | Implemented behavior | Evidence |
|---|---|---|---|
| 5 or more functions | Works | Patient records; medication catalog; batch inventory; prescriptions; Rx/OTC dispensing; personal history/profile; branch selection. | [code](https://github.com/Code-stlr/Pharmacy_IS/blob/4062d9ec2bbc5907bcc72d6b75a5cf204a3f3b66/backend/pharmacy/services.py) |
| Multi-language | Works | English, Kazakh and Russian labels and application error messages; language switch and dictionary checks. | [code](https://github.com/Code-stlr/Pharmacy_IS/blob/4062d9ec2bbc5907bcc72d6b75a5cf204a3f3b66/frontend/src/locales.ts) |
| Search | Works | Search patients, medications and prescriptions; patient directory also filters by preferred branch. Optional external metasearch is separate. | [code](https://github.com/Code-stlr/Pharmacy_IS/blob/4062d9ec2bbc5907bcc72d6b75a5cf204a3f3b66/backend/pharmacy/api.py) |
| Admin panel | Works | Users/roles, branches and reference-data controls; confirmation and dependency checks protect deletions. | [code](https://github.com/Code-stlr/Pharmacy_IS/blob/4062d9ec2bbc5907bcc72d6b75a5cf204a3f3b66/backend/pharmacy/admin_api.py) |

Status describes the implemented educational demo, supported by repository tests and the recorded checks below. External provider search and the visual stock-request prototype are not counted as completed core functions.

![Live dashboard](../../docs/screenshots/endterm-overview.png)

![Medication search](../../docs/screenshots/endterm-search.png)

![Administrator categories](../../docs/screenshots/endterm-admin.png)

Captures: 30 November 2026, hosted demo, fictional training data.

## 6. How to run

Docker Desktop with Linux containers and Compose v2, and Git. Images use Python 3.14, Node 24 and PostgreSQL 17.

```powershell
git clone https://github.com/Code-stlr/Pharmacy_IS.git
cd Pharmacy_IS
Copy-Item .env.example .env
# In .env, replace DJANGO_SECRET_KEY and POSTGRES_PASSWORD
# with unique local values. Keep .env out of Git.
docker compose up --build -d --wait
docker compose exec backend python manage.py seed_demo --full
docker compose exec backend python manage.py create_demo_users --shared-demo
```

Open http://localhost:8081. These steps describe a fresh local clone with the default PostgreSQL container and legacy demo logins. Do not copy the team's private environment file. Neon email/Google sign-in needs the separate managed configuration in docs/neon-auth.md; external search providers need their own optional API keys.

Local demo IDs: `patient_demo`, `pharmacist_demo`, `admin_demo`. Public fictional demo password: `Demo-Pharmacy-2026!`. For managed staff demo logins, see [DEMO_ACCOUNTS.md](../../DEMO_ACCOUNTS.md).

## 7. AI use and testing

| Tool | Use | Checks |
|---|---|---|
| Codex | Architecture planning, code/migrations, translations and test drafts. | Ehsan directed scope and personally reviewed the features he committed. Automated checks cover permissions, stock rules and UI behavior. |
| Codex | Documentation, analysis and diagrams; this report used the humanizer skill. | Checked diagrams against current models/API roles and linked claims to repository evidence. Yerdos reports selecting and running his AI-assisted RBAC scenarios. |

Ehsan also recalls possible brief Antigravity use, with no specific contribution identified. Other members' individual AI use is not established by their role titles. The root AI_USAGE.md records the scope and verification limits.

[AI_USAGE.md](../../AI_USAGE.md).

| Test | Scope | Recorded result |
|---|---|---|
| Backend/PostgreSQL | Authorization, validation, stock transactions, concurrency, branches and account flows. | 30 Nov: 82 backend tests plus a separate legacy-deletion test passed (recorded in docs/neon-auth.md). |
| Frontend and build | Auth states, signup checks, UI behavior and production compilation. | 30 Nov: 36 frontend tests and production build passed (docs/neon-auth.md). |
| RBAC browser checks | Role tampering, protected routes/APIs, patient restrictions and sign-out. | Yerdos, 30 Nov: 15 passed in 17.1 s after test-session reuse (docs/rbac-edge-case-report.md). |
| Live flows and schema | Managed login, verification/recovery/session revocation; API documentation. | Live auth checks recorded 28 Nov. Latest full schema check still reports StockRequestViewSet and StockSerializer annotations; core test passes do not imply a clean schema check. |

These are dated repository results, not a new full acceptance run. Sources: [Neon verification](../../docs/neon-auth.md), [RBAC test report](../../docs/rbac-edge-case-report.md). Read-only live captures were taken on 30 November 2026.

## 8. Known problems and plan until the final

The hosted demo exists. The remaining agreed task is to record a repeatable restore rehearsal and verify the hosting setup for the final demonstration.

| Task | Owner | Priority | Deadline |
|---|---|---|---|
| Verify a backup restore in an isolated database and recheck the hosted demo: health, login, roles, branch stock and dispensing. Record the procedure and results. | Mukhammed: restore check. Yerassyl: hosting. Ehsan coordinates. | High | Before the final demonstration |

We confirm that everything in this report is true and can be found in our GitHub repository.
