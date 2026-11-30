# Start Pharmacy IS locally

This guide starts a fresh local copy using Docker. It creates a separate PostgreSQL volume for that copy of the project. You do not need the team's private configuration, a Neon account or external search keys.

## 1. Install and open the required tools

Install Git and Docker Desktop. Open Docker Desktop and wait until its engine is running. Use Linux containers and Docker Compose v2. Open PowerShell in a folder where you want to keep the project.

```powershell
git --version
docker compose version
docker info
```

If `docker info` cannot reach the engine, finish starting Docker Desktop before continuing. The first build downloads images and dependencies, so it needs an internet connection and may take several minutes.

## 2. Download the repository

```powershell
git clone https://github.com/Code-stlr/Pharmacy_IS.git
cd Pharmacy_IS
Copy-Item .env.example .env
notepad .env
```

For an existing checkout, keep its `.env`; do not overwrite it with the example.

On macOS/Linux, use `cp .env.example .env` and your text editor instead of `Copy-Item` and Notepad. The Docker commands below are the same.

## 3. Set three private values

Replace these placeholders in `.env`, save the file, and close the editor:

| Setting | What to enter |
|---|---|
| `DJANGO_SECRET_KEY` | A long random application secret; use at least 50 characters. |
| `POSTGRES_PASSWORD` | A strong, unique password for this local database. |
| `DEMO_PASSWORD` | A strong password for the three new local demo logins. |

Keep `DJANGO_DEBUG=true` and the default localhost settings for this local exercise. Leave the optional `PG*`, `COMPOSE_FILE`, `NEON_AUTH_URL`, issuer and audience lines commented out. External search key placeholders can remain unchanged: they are not needed for searching the application's records.

`.env` contains your local credentials and is ignored by Git. Never copy a real configuration into README files, reports or issues.

## 4. Build and start

From the repository root:

```powershell
docker compose up --build -d --wait
docker compose ps
```

Expected result: PostgreSQL, backend and frontend containers are running. PostgreSQL and the backend should be healthy. Django migrations run before the backend starts accepting requests; the frontend waits for backend readiness. The frontend listens only on localhost port 8081.

## 5. Create fictional data and local logins

```powershell
docker compose exec backend python manage.py seed_demo --full
docker compose exec backend python manage.py create_demo_users
```

The seed creates a reproducible fictional dataset. The account command reads `DEMO_PASSWORD` from the container environment, supplied through `.env`. It creates missing accounts and preserves existing passwords, roles and records. See [seed data](../seed/README.md) for dataset sizes and rerun behavior.

Open [localhost:8081](http://localhost:8081):

| Username | Role | Try this |
|---|---|---|
| `admin_demo` | Admin | Open Admin panel, inspect categories and users. |
| `pharmacist_demo` | Pharmacist | Search medication stock, create a prescription and dispense. |
| `patient_demo` | Patient | View your own prescriptions/history and profile. |

Use your own `DEMO_PASSWORD` for these new accounts. A fresh local setup has username/password sign-in. Email verification, Google sign-in and email recovery belong to the optional managed-auth setup in [Neon configuration](neon-auth.md).

## 6. Check the application

```powershell
Invoke-RestMethod http://localhost:8081/api/health/
docker compose logs --tail 50 backend
```

The readiness endpoint should return `status: ok`. It checks the database connection. After signing in, confirm that records load, try a medication search and switch the interface language.

For a short workflow, sign in as the pharmacist, open Prescriptions, then Dispense. Select a matching patient, active prescription line and unexpired batch. Dispense a small permitted quantity and check that stock decreases and history contains the operation. See the [application guide](application.md) for the complete demo flow.

## Stop, restart and update

```powershell
# Stop containers; keep the database volume.
docker compose down

# Start again.
docker compose up -d --wait

# After pulling source changes, rebuild and start.
git pull --ff-only
docker compose up --build -d --wait
```

Do not add `--volumes` to `down` unless you intend to erase this local database. Seeds do not reset stock or account passwords. Changing `DEMO_PASSWORD` in `.env` only affects newly created demo accounts; it does not change existing passwords. An existing PostgreSQL volume also keeps its database password. Use an authorized password-change workflow instead of deleting data to resolve a mismatch.

If you cloned a version from before the repository cleanup, the code is now under `src/backend/` and `src/frontend/`. Run Compose from the repository root so it uses the updated build paths.

## Troubleshooting

| Problem | What to check |
|---|---|
| Docker engine connection error | Start Docker Desktop, wait for readiness and run `docker info` again. |
| Port 8081 is already used | Stop the other local application, or choose a free host port in `docker-compose.yml`. |
| Backend exits during startup | Check `docker compose logs --tail 100 backend`; verify `.env`, database access and Docker image downloads. |
| No accounts or empty lists | Run both seed/account commands in step 5. Wait for the lists to finish loading after sign-in. |
| Demo password rejected | Use the password from when the account was created. Rerunning the command preserves it. |
| Local page shows Email/Google sign-in | Check whether `NEON_AUTH_URL` or a managed Compose override is enabled. Use the matching managed setup and staff IDs, not the local demo usernames. |
| Database password authentication fails | An existing volume may use an older password, or `PG*` variables may point to another database. Check your configuration without posting secrets. |
| External metasearch does not work | Configure provider keys separately; ordinary patient/medication/prescription search does not need them. |

## Development and tests

For host development, use Python 3.14, Node 24 and PostgreSQL 17. Export the settings from `.env` into your shell; Django does not load this file automatically outside Compose. The [application guide](application.md#development-without-container-rebuilds) gives the development commands.

Run the backend tests inside the local container:

```powershell
docker compose exec backend python -m pytest -p no:cacheprovider -q
```

Run frontend unit tests and a production build from the repository root:

```powershell
cd src/frontend
npm ci
npm test
npm run build
```

For the separate acceptance stack, return to the repository root, install Chromium, set a private test password and run the verification script:

```powershell
cd src/frontend
npx playwright install chromium
cd ../..
# Set DEMO_PASSWORD in this shell to your private acceptance-test password.
./scripts/verify.ps1
```

The acceptance script uses its own project and database on port 8181. Browser scenarios write fictional records and consume small stock quantities there. The full script currently stops at the known API schema annotation warnings; do not describe that full command as passing until those warnings are resolved. Individual backend, frontend and browser results are recorded separately in [Neon notes](neon-auth.md) and the [RBAC report](rbac-edge-case-report.md).

## Managed Neon deployment

The public hosted demo uses a separate managed configuration. Follow [Neon setup](neon-auth.md) for database credentials, trusted domains, managed identity and existing-account linking. Staff IDs and operator provisioning are documented in [demo accounts](../DEMO_ACCOUNTS.md). No passwords are distributed in this repository. Local startup does not replace or migrate the hosted database.
