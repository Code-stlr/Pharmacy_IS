# AI use and verification

Updated 30 November 2026 for the end-term report.

The repository cleanup on the same date used Codex to draft English, Russian and Kazakh README versions and the start guide, move application code under `src/`, update paths and remove the hardcoded shared demo password from the current source. New demo accounts now require a privately supplied `DEMO_PASSWORD`. The allergy seed catalog is stored in `seed/`. Existing database credentials and records were not changed, and Git history was not rewritten. Validation of this cleanup is recorded in [repository checks](docs/repository-checks.md).

## Tools and scope

Codex assisted with scope and architecture planning, the React/Django scaffold, models, migrations and fictional seeds, authentication and permissions, transactional dispensing, branch workflows, translations, tests and documentation. It also helped with the Neon database/authentication integration and subsequent signup, account-deletion and loading changes. Ehsan directed these tasks and approved the scope and architecture. Work committed as `MrEhsan` belongs to Ehsan's assisted workflow.

Codex helped prepare the group report, compare the current models and API permissions with the diagrams, and produce the diagram images. The humanizer skill was used to edit the report's prose. The competitor section carries forward the official-source research dated 8 November 2026; advertised vendor features were not independently tested. Prices and Kazakhstan availability were not verified.

Ehsan recalls possible brief use of Antigravity, but has not identified a specific contribution from it. No task is attributed to that tool in the report. Other members' tool use is recorded only where the member has supplied evidence. Yerdos states in his [RBAC report](docs/rbac-edge-case-report.md) that AI drafted test code and he selected scenarios, ran the tests and recorded results.

## What people reviewed

Ehsan confirmed on 30 November that he personally reviewed every feature he committed. This does not establish another member's review or authorship. Team roles describe responsibility, while commit authors and linked artifacts provide contribution evidence.

The report and diagrams were checked against `src/backend/pharmacy/models.py`, API routes, branch/role rules and the dispensing service. The ER diagrams distinguish application foreign keys from the logical Neon identity link. The use-case diagram excludes the stock-request prototype, which currently has no persistent request model or stock movement.

## Automated and browser checks

Codex performed automated checks during implementation. The [Neon integration record](docs/neon-auth.md) documents the dates, scope and results: on 30 November, 82 backend tests plus a separately added legacy-deletion test passed, alongside 36 frontend tests and the production build. These are recorded implementation results, not a new full test run made while preparing the report. The latest full schema check reports missing annotations for `StockRequestViewSet` and `StockSerializer.get_other_branches`.

Yerdos's [30 November RBAC report](docs/rbac-edge-case-report.md) records 15 passing browser tests after reducing repeated logins by reusing role sessions. That change is in the test code and does not weaken application rate limits.

Earlier managed-auth checks covered delivered verification/reset codes, login, session restoration, Google sign-in, logout and session revocation. Database migration verification compared record counts and row hashes; the [migration notes](docs/neon-auth.md) distinguish those checks from production readiness.

For this report, read-only browser captures on 30 November confirmed the loaded hosted dashboard, a Paracetamol search result and administrator category controls. These screenshots do not prove every workflow passed on that date. The Word/PDF layouts were rendered and visually reviewed. No real patient records or secret environment files were added to the report package.

## Changes and limits

Examples of reviewed changes include prescription-first locking for atomic dispensing, branch filtering that preserves patient access rules, independently scrolling navigation, live managed-session checks and loading only the current screen's required records. Tests and source links support the relevant claims; AI output alone is not evidence of correctness.

The system is an educational MVP with fictional data. Ingredient-keyword allergy checks are not clinical decision support. Managed email/OAuth setup and external provider search depend on service configuration. Team rehearsal, instructor acceptance and every student's individual explanation are human activities and are not established by automated test results.

The agreed final task is to rehearse a backup restore in an isolated database and verify the hosted demo before the final demonstration. Mukhammed coordinates the restore check, Yerassyl coordinates hosting checks and Ehsan coordinates the team.
