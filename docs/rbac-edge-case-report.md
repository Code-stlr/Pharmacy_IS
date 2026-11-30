# Report: 5 failing RBAC edge-case browser tests (W13-01)

**Author:** Daulet Yerdos (ID: 24B031730), Testing, Analytics & Integration  
**File:** `src/frontend/e2e/rbac-edge-cases.spec.ts` (Playwright, 15 tests)

## Problem

The first run (23.11.2026) gave **10 passed, 5 failed**. Repeated runs gave the same result.

| Failed test | Failure |
| :-- | :-- |
| EC-05: role tampering in localStorage | Sign-in did not complete |
| EC-06: patient gets 403 on `/api/admin/users/` | Sign-in did not complete |
| EC-06: patient gets 403 on `/api/admin/medications/` | Sign-in did not complete |
| EC-06: patient gets 403 on `/api/admin/patients/` | Sign-in did not complete |
| EC-07: Back button after Sign out | Sign-in did not complete |

All five failed in the `signIn` helper (the "Overview" link never appeared), before reaching any access-control check. They are **not** access-control failures.

## Cause

Every test signed in again, so one run made 15 logins. Exactly the first 10 logins succeeded and the 11th onwards failed, in every run. `LoginView` in `auth.py` uses `AnonRateThrottle`, so the most likely cause is login rate limiting. This was not confirmed in the backend logs.

## Fix

Only the test file changed; no application code or security setting was touched.

- Each role (admin, patient, pharmacist) signs in once; the session is saved (`storageState`) and reused by the other tests.
- Only EC-01 and EC-07 sign in again, because sign-in and sign-out are what they test.
- Logins per run: 15 → 5.

## Result

Run 30.11.2026: **15 passed (17.1 s)**. This is consistent with the rate-limit explanation. No access-control weakness was found in the tested scenarios.

## Note

Test code was drafted with AI assistance; I selected the scenarios, ran the tests and recorded the results.
