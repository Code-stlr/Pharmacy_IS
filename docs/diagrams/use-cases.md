# Pharmacy IS use cases

![Implemented UML use cases](use-cases.png)

Three actors: Patient, Pharmacist and Administrator. Each uses the same application and authentication flow. Administrators can perform the staff workflows as well as administrator-only actions. Doctors and suppliers are stored records, not login actors. Stock transfer requests are excluded: the current endpoint returns demonstration responses without a persistent request model or stock movement.

Patients register with verified email, recover access, choose a preferred branch, view only their own clinical history and delete their patient login with confirmation. Staff manage patients/allergy selections, create prescriptions, receive batches, search and dispense. Administrators manage users/roles, branches and eligible reference data; protected history prevents unsafe deletions.

Rx dispensing checks patient, medication, prescription state, dates, remaining authorized quantity, branch stock and ingredient-keyword allergy conflicts. OTC dispensing omits the prescription line. Rejections roll back stock/history changes. The keyword check is an educational rule, not clinical decision support.

Sources: `src/backend/config/urls.py`, `src/backend/pharmacy/api.py`, `admin_api.py`, `branches.py`, `services.py`, `account_views.py`, `neon_account_views.py` and the React screens. [Editable SVG](use-cases.svg).
