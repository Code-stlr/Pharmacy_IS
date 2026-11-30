# Fictional demo data

This directory contains the allergy catalog in [allergies.json](allergies.json). The Django `seed_demo` command reads that file and creates the remaining fictional patients, medications, batches, prescriptions and dispensing history from deterministic rules in [seed_demo.py](../src/backend/pharmacy/management/commands/seed_demo.py).

From the repository root, with the local stack running:

```powershell
docker compose exec backend python manage.py seed_demo --full
docker compose exec backend python manage.py create_demo_users
```

Set a private `DEMO_PASSWORD` in `.env` before starting the containers. The account command reads it for new `admin_demo`, `pharmacist_demo` and `patient_demo` accounts; it does not reset existing passwords.

On a fresh database, the full seed creates 104 fictional patients, 103 prescriptions, 102 dispensing transactions, 27 medications, 106 batches and five allergy entries. The history actor is inactive and cannot sign in. The small seed, without `--full`, provides the minimal workflow fixtures.

Reruns preserve existing records and stock. The full seed uses relative dates so fresh demo prescriptions and regular batches are usable; one deliberately expired batch supports validation demonstrations. Ingredient-keyword matching is an educational rule, not clinical allergy screening.

This is generated training data, not a database dump or real patient information. The backend Docker image includes this directory at `/app/seed/`.
