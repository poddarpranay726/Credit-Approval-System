# Credit System API

Django REST API for customer registration, loan eligibility, and loan management. Runs with PostgreSQL, Redis, and Celery.

---

## Run with Docker (single command)

From the project root (folder containing `docker-compose.yml`):

```bash
docker compose up --build
```

- **First run:** Builds images, starts Postgres & Redis, runs migrations, then starts Django on port **8000** and Celery worker.
- **API base URL:** `http://127.0.0.1:8000/`
- Stop with `Ctrl+C`. Run in background with: `docker compose up --build -d`

### Optional: Load initial data (Excel)

If you have `customer_data.xlsx` and `loan_data.xlsx` in the project root:

```bash
docker compose exec web python manage.py load_initial_data
```

---

## API endpoints (Postman)

| Method | URL | Body (JSON) |
|--------|-----|-------------|
| POST | `http://127.0.0.1:8000/register/` | `first_name`, `last_name`, `age`, `phone_number`, `monthly_income` |
| POST | `http://127.0.0.1:8000/check-eligibility/` | `customer_id`, `loan_amount`, `interest_rate`, `tenure` |
| POST | `http://127.0.0.1:8000/create-loan/` | `customer_id`, `loan_amount`, `interest_rate`, `tenure` |
| GET | `http://127.0.0.1:8000/view-loan/<loan_id>/` | — |
| GET | `http://127.0.0.1:8000/view-loans-by-customer/<customer_id>/` | — |

Set **Content-Type: application/json** and use **raw JSON** body in Postman.

---

## Run without Docker (local)

1. Create and use a virtualenv, then: `pip install -r requirements-docker.txt` (or your full `requirements.txt`).
2. Start PostgreSQL and Redis locally.
3. Set env: `DB_HOST=localhost`, `CELERY_BROKER_URL=redis://127.0.0.1:6379/0`.
4. `python manage.py migrate && python manage.py runserver`
