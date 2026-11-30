# Repository cleanup checks

Date: 30 November 2026.

## Scope

The cleanup adds course metadata, ID-only contribution tables, English/Russian/Kazakh README versions and a step-by-step start guide. Application code is under `src/backend/` and `src/frontend/`; Compose build paths, helper scripts and documentation references follow that layout. Backend readiness now waits for the HTTP health endpoint after migrations, so the frontend and first seed commands follow startup. The allergy seed catalog is in `seed/allergies.json` and is consumed by the Django seed command.

New local and managed demo accounts require an operator-supplied `DEMO_PASSWORD`. The legacy `--shared-demo` flag no longer supplies a hardcoded value. Existing records, account passwords and stock are preserved. No hosted migration or credential rotation was performed.

## Verification

| Check | Result |
|---|---|
| Frontend unit tests | 36 passed from `src/frontend/`. |
| Backend/PostgreSQL tests | 91 passed, with 26 passing subtests, against the isolated cluster. |
| Frontend production build | Passed; the existing large-bundle advisory remains. |
| Compose configuration | Default and isolated acceptance configurations parse successfully. |
| Native fresh-start smoke | Passed against a separate PostgreSQL 17 cluster on localhost port 55449. |
| Full seed | Fresh database contained 104 patients, 103 prescriptions, 102 dispensing transactions, 27 medications, 106 batches and five allergy entries. |
| Demo accounts | All three new local accounts accepted a generated private password; admin/pharmacist/patient access checks passed. |
| Seed reruns | Preserved batch IDs/stock and existing accounts. |
| Managed password helper | Resolved the moved frontend SDK and produced a verified Better Auth password hash. |
| Documentation links | Checked local targets for the README versions, start guide, seed guide and AI disclosure. |

## Credential and contribution checks

The current source/documentation scan found no retired shared demo password, private `.env` secret values or matches for the checked private-key/GitHub/AWS credential patterns. Local environment files, keys, database dumps and submission DOCX/PDF files are ignored. This check does not erase earlier commits or establish that Git history contains no secrets. Previously published credentials require rotation before they can protect restricted access.

Four listed accounts have contribution evidence in the reviewed default-branch history. No default-branch commit was found for `Mukhammed006`; the README records the assigned database role and marks individual evidence pending. Another member cannot create that evidence on the student's behalf.

## Verification limits

Docker Desktop's Linux engine was unavailable, so a fresh Docker image build and complete container startup were not performed. Compose configuration, the frontend build, the isolated native database startup and application behavior were checked separately. The existing API schema annotation warnings remain outside this cleanup. No new full browser acceptance run was made.
