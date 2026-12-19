# Healthcare Backend (Django + DRF + PostgreSQL + JWT)

## Setup
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then fill in real values
python manage.py migrate
python manage.py runserver
```
PostgreSQL via Docker: `docker run -d --name healthcare_pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=healthcare_db -p 5433:5432 postgres:15`

## Endpoints
Send `Authorization: Bearer <access token>` on everything except register/login.

| Method | URL | Purpose |
|---|---|---|
| POST | /api/auth/register/ | `{name,email,password}` |
| POST | /api/auth/login/ | `{email,password}` -> `access` + `refresh` |
| POST/GET | /api/patients/ | create / list your patients |
| GET/PUT/DELETE | /api/patients/<id>/ | one patient |
| POST/GET | /api/doctors/ | create / list all doctors |
| GET/PUT/DELETE | /api/doctors/<id>/ | one doctor |
| POST/GET | /api/mappings/ | `{patient,doctor}` / list mappings |
| GET | /api/mappings/<patient_id>/ | doctors of a patient |
| DELETE | /api/mappings/<id>/ | remove a mapping |
