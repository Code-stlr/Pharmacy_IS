# RBAC test coverage matrix

**Author:** Daulet Yerdos (ID: 24B031730), Testing, Analytics & Integration  
**Date:** 30.11.2026  
**Based on:** `urls.py`, `api.py`, `admin_api.py`, `auth.py`, `models.py`, `tests.py`, `test_workflows.py`, `test_admin.py`, `test_health.py`, `e2e/admin.spec.ts`, `e2e/workflows.spec.ts`, `e2e/acceptance.spec.ts`, `e2e/prescription.spec.ts`, `e2e/rbac-edge-cases.spec.ts`

Legend: ✅ covered by a test, ❌ not covered, `—` not applicable.  
Tests: **TA** `test_admin.py`, **TW** `test_workflows.py`, **TH** `test_health.py`, **E-A** `admin.spec.ts`, **E-W** `workflows.spec.ts`, **E-P** `prescription.spec.ts`, **E-C** `acceptance.spec.ts`, **EC** `rbac-edge-cases.spec.ts`.

## 1. Access rules (from the code)

- `role()` returns Admin (superuser or group), Pharmacist, Patient, or `None` for a guest and for a user without a group.
- `DomainPermission`: Admin and Pharmacist may use every method a viewset offers. Patient is read-only. Guest and users without a group are denied (403).
- For a Patient, `get_queryset` returns only their own patients, prescriptions and dispensings. Every other resource returns an **empty list** (status 200, not 403).
- Public viewsets expose no DELETE. Batches, prescriptions and dispensings are GET/POST only, stock is GET only.
- `/api/admin/*` uses `AdminOnly` (active user with role Admin).

## 2. Public API (`/api/...`)

| Resource | Guest | Patient | Pharmacist | Admin |
| :-- | :-- | :-- | :-- | :-- |
| `patients` | 403 ✅ TW | own record only ✅ TW; write 403 ❌ | read, create, patch ✅ TW, E-P | ❌ |
| `prescriptions` | ❌ | own only ✅ TW; write 403 ❌ | create ✅ TW, E-P | ❌ |
| `dispensings` | ❌ | own only ✅ TW; POST 403 ✅ TW | POST ✅ TW, E-W; DELETE 405 ✅ TW | ❌ |
| `categories` | ❌ | empty list ❌; write 403 ❌ | create ✅ TW | ❌ |
| `medications` | ❌ | empty list ❌; write 403 ❌ | search ✅ E-W | ❌ |
| `batches` | ❌ | empty list ❌ | read ✅ E-W; PATCH 405 ✅ TW | ❌ |
| `suppliers` | ❌ | empty list ❌ | ❌ | ❌ |
| `doctors` | ❌ | empty list ❌ | read (prescription form) ✅ E-P, indirect | ❌ |
| `allergies` | ❌ | empty list ❌ | ❌ (API); allergy rules ✅ TW | ❌ |
| `stock` | ❌ | empty list ❌ | summary and filters ✅ TW | ❌ |

A user without a group is tested on `/api/patients/` only (TW).

## 3. Auth endpoints

| Endpoint | Check | Covered |
| :-- | :-- | :-- |
| `login` | CSRF token required | ✅ TW |
| `login` | wrong credentials show an error, no session | ✅ E-C |
| `login` | rate limit (`AnonRateThrottle`) | ❌ (observed in browser tests, not asserted) |
| `register` | creates only Patient even with `role: Admin` | ✅ TW |
| `register` | weak password, future birth date rejected | ✅ TW |
| `logout` | requires CSRF; `me` denied afterwards | ✅ TW |
| `me` | PATCH cannot change role or `is_superuser` | ✅ TW |
| `patient` | only `phone` can be edited, other fields 400 | ✅ TW |
| `patient`, `me` | guest access | ❌ (only `me` after logout) |

## 4. Admin API (`/api/admin/...`)

| Resource | Guest, Patient, Pharmacist | Admin |
| :-- | :-- | :-- |
| `users` | 403 on GET/POST/PATCH/DELETE ✅ TA | CRUD, hashed password, self and last-admin protection ✅ TA |
| `categories` | ✅ TA | CRUD, 409 when in use ✅ TA |
| `medications` | ✅ TA | create, delete, 409 with stock ✅ TA |
| `patients` | ✅ TA | ❌ |
| `suppliers` | ✅ TA | ❌ |
| `doctors` | ✅ TA | ❌ |

## 5. Other endpoints

| Endpoint | Covered |
| :-- | :-- |
| `/api/health/` (public) | ✅ TH |
| `/api/schema/`, `/api/docs/` (guest 403) | ✅ TH |
| `/api/metasearch/` | ❌ public by design (`AllowAny`), no test; see gap 3 |

## 6. Browser (UI)

| Check | Covered |
| :-- | :-- |
| Guest opens `/admin` and the result is asserted | ❌ (EC-01 visits as guest but asserts nothing for the guest) |
| Patient opens `/admin`: Access restricted, subpaths, case, query, localStorage | ✅ EC |
| Pharmacist opens `/admin`: Access restricted, API 403 | ✅ E-A, EC |
| Admin opens `/admin` and manages users and categories | ✅ E-A, EC |
| Admin panel link hidden for Patient and Pharmacist | ✅ EC, E-A |
| "Inventory batches" link hidden for Patient | ✅ E-W |
| Patient session gets 403 on admin API | ✅ EC |
| Sign out, then Back, does not restore the admin panel | ✅ EC |

## 7. Gaps by priority

1. **Patient on reference and stock endpoints.** The API returns an empty list with 200, and no test asserts it. Patient writes are tested only for dispensings.
2. **Admin positive paths.** No test signs in as Admin on the public endpoints, or reads `/api/admin/patients|suppliers|doctors/`.
3. **`/api/metasearch/` is open to guests.** `search_engine/views.py` uses `AllowAny` and no authentication. Each request calls three external search providers (Google/SerpAPI, Tavily, Exa) with the project's API keys (`.env.example`). Anyone can trigger paid calls and use up the quota. No throttle is set in this view; a global throttle in `settings.py` was not reviewed. Suggested fix: require login (any role) or add a throttle. This is a finding to report to the team, not a confirmed incident.
4. **Guest on the public API.** Only `/api/patients/` is tested, the rest follows from the shared permission class but is not verified.
5. **Guest on `/admin` in the browser.** Expected behaviour is not asserted.
6. **Inactive account, role changed during a session.** Not tested.
7. **Login rate limit.** Seen as a side effect, not asserted.

## 8. Tests added for the gaps

`backend/pharmacy/test_rbac_matrix.py`: guest and unassigned user on every endpoint, patient empty lists, patient create 403, admin read paths. This is meant to cover gaps 1, 2 and part of 4. **Status: written, not yet run.** Gaps 3, 5, 6 and 7 are open.

*Prepared with AI assistance. I selected what to check and I run the tests.*
