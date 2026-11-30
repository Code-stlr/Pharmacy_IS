# Pharmacy IS entity relationship diagrams

Updated 2026-11-30 from `src/backend/pharmacy/models.py` and the Django migrations. The two views describe one application schema. PK = primary key, FK = foreign key, UK = unique key. The diagrams select fields for readability; the models contain the full definitions.

## Prescriptions, inventory and dispensing

![Domain ER diagram](domain-erd.png)

```mermaid
erDiagram
 direction LR
 Category ||--o{ Medication : classifies
 Medication ||--o{ DrugBatch : stocked_as
 Supplier ||--o{ DrugBatch : supplies
 Branch ||--o{ DrugBatch : holds
 Patient ||--o{ Prescription : receives
 Doctor ||--o{ Prescription : issues
 Prescription ||--o{ PrescriptionLine : contains
 Medication ||--o{ PrescriptionLine : prescribed
 Patient ||--o{ DispensingTransaction : receives
 User ||--o{ DispensingTransaction : records
 DrugBatch ||--o{ DispensingTransaction : supplies
 PrescriptionLine o|--o{ DispensingTransaction : authorizes
 Category {
  bigint id PK
  string name UK
 }
 Medication {
  bigint id PK
  bigint category_id FK
  string name
  string active_ingredient
  boolean requires_prescription
 }
 Supplier {
  bigint id PK
  string name UK
 }
 Branch {
  bigint id PK
  string code UK
 }
 DrugBatch {
  bigint id PK
  bigint branch_id FK
  bigint medication_id FK
  bigint supplier_id FK
  string lot_number
  int stock_quantity
  date expires_on
  decimal unit_price
 }
 Patient {
  bigint id PK
  string reference UK
 }
 Doctor {
  bigint id PK
  string license_number UK
 }
 Prescription {
  bigint id PK
  bigint patient_id FK
  bigint doctor_id FK
  string status
 }
 PrescriptionLine {
  bigint id PK
  bigint prescription_id FK
  bigint medication_id FK
  int quantity_prescribed
 }
 User {
  int id PK
  string username UK
 }
 DispensingTransaction {
  bigint id PK
  bigint patient_id FK
  int pharmacist_id FK
  bigint batch_id FK
  bigint prescription_line_id FK "nullable for OTC"
  int quantity
  decimal unit_price
 }
```

## Accounts, branches, allergies and audit

![Accounts and audit ER diagram](accounts-erd.png)

```mermaid
erDiagram
 direction LR
 User ||--o| NeonIdentity : linked_by
 User ||--o| UserBranch : assigned_by
 Branch ||--o{ UserBranch : employs
 User o|--o| Patient : optional_login
 Branch o|--o{ Patient : preferred_by
 Patient ||--o{ PatientAllergy : has
 Allergy ||--o{ PatientAllergy : selected_in
 Patient o|--o{ PatientAccessLog : audited
 User o|--o{ PatientAccessLog : acts
 Branch ||--o{ PatientAccessLog : context
 User {
  int id PK
  string username UK
 }
 NeonIdentity {
  bigint id PK
  int user_id FK,UK
  string subject UK "managed identity ID, logical link"
 }
 UserBranch {
  bigint id PK
  int user_id FK,UK
  bigint branch_id FK
 }
 Branch {
  bigint id PK
  string code UK
  string address
  decimal latitude
  decimal longitude
 }
 Patient {
  bigint id PK
  int user_id FK,UK "nullable"
  bigint preferred_branch_id FK "nullable"
 }
 PatientAllergy {
  bigint id PK
  bigint patient_id FK
  bigint allergy_id FK
 }
 Allergy {
  bigint id PK
  string name UK
  string ingredient_keyword
 }
 PatientAccessLog {
  bigint id PK
  bigint patient_id FK "nullable after deletion"
  int actor_id FK "nullable after deletion"
  bigint branch_id FK
  bigint patient_record_id "historical ID"
  bigint actor_user_id "historical ID"
  string action
 }
 AuthRateLimit {
  bigint id PK
  string key UK
  int attempts
  float expires_at
 }
```

`PatientAllergy` represents Django's implicit `pharmacy_patient_allergies` join table. `User` is `auth_user`; roles use Django Group and its standard membership tables, omitted here. `AuthRateLimit` has no domain FK. A Patient can have no login, and a User can have no Patient. A staff account has at most one UserBranch assignment. A patient preference is optional and does not limit staff access to shared records.

Neon owns its separate managed authentication schema. NeonIdentity.subject is a logical identity mapping, not a PostgreSQL FK into neon_auth. Managed users, sessions and credentials are intentionally outside these application ER views. Account deletion can detach a retained Patient and preserve access-log identifiers. Dispensing location is derived from DrugBatch.branch_id.

Composite unique constraints: Medication(name, strength, dosage_form); DrugBatch(branch_id, medication_id, lot_number); PrescriptionLine(prescription_id, medication_id); PatientAllergy(patient_id, allergy_id). Nullable prescription_line_id supports OTC dispensing. Prescription-first row locks and an atomic transaction protect stock and prescription quantities.

Editable sources: [domain](domain-erd.mmd), [accounts](accounts-erd.mmd). Vector exports: [domain](domain-erd.svg), [accounts](accounts-erd.svg).
