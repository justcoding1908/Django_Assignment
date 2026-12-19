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

## Testing the API

**Swagger UI (in the browser):** start the server, open `http://127.0.0.1:8000/api/docs/`.
Call `POST /api/auth/login/`, click **Authorize**, paste the `access` token, then use **Try it out** on any endpoint.
(The raw OpenAPI schema is at `/api/schema/`.)

**Postman:** import `postman/Healthcare_Backend.postman_collection.json`.
Run requests in order (or use the Collection Runner): Register -> Login (the token is saved automatically) -> Patients -> Doctors -> Mappings -> Cleanup.
Change the `base_url` collection variable to test a deployed URL.
Requests marked "(expect 400/401)" demonstrate validation and auth errors.

Opening `http://127.0.0.1:8000/` itself shows a 404. That is expected: this is an API with no home page.
