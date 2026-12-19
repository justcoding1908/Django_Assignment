# Healthcare Backend API

A REST API for managing patients, doctors and patient-doctor assignments, built with **Django**, **Django REST Framework**, **JWT authentication** and **PostgreSQL (Supabase)**.

| | |
|---|---|
| **Live Swagger UI** | https://healthcare-backend-e5ud.onrender.com/api/docs/ |
| **Live API base URL** | https://healthcare-backend-e5ud.onrender.com/api/ |
| **Full documentation** | [DOCUMENTATION.md](DOCUMENTATION.md) (also as [PDF](DOCUMENTATION.pdf)) |

> The live site runs on Render's free tier, which sleeps when idle. **The first request can take 30-60 seconds** to wake it up. After that it responds normally.

---

## Quick start for evaluators: test the live API in 2 minutes

The easiest way is the Swagger UI in your browser. No installation is needed.

1. Open **https://healthcare-backend-e5ud.onrender.com/api/docs/**
2. **Register:** open `POST /api/auth/register/` > **Try it out** > enter a body such as:
   ```json
   {"name": "Test User", "email": "test@example.com", "password": "StrongPass123"}
   ```
   > Click **Execute**. Expect `201`. The password must be at least 8 characters and not too common.
3. **Log in:** open `POST /api/auth/login/` > **Try it out** with:
   ```json
   {"email": "test@example.com", "password": "StrongPass123"}
   ```
   > Click **Execute**. The response contains an `access` token and a `refresh` token.
4. **Copy the `access` token.** Copy only the long string that starts with `eyJ...`, without the quotation marks. Do **not** copy the `refresh` token.
5. **Click the green `Authorize` button** (padlock icon) at the top right of the Swagger page.
6. **Paste the access token** into the `jwtAuth` **Value** box. Do **not** type the word `Bearer`. Swagger adds it for you.
7. Click **Authorize** inside the popup, then **Close**. The padlocks next to the endpoints now look closed.
8. **Now try any endpoint** (patients, doctors, mappings). Every one of them needs the token.

**Things to know**
- Without authorizing, protected endpoints return **`401 Authentication credentials were not provided`**. This is expected and proves the endpoints are secured.
- Access tokens expire after **60 minutes**. If you start getting 401 again, log in again and re-authorize.
- Reloading the browser page clears the token, so authorize again after a reload.
- Suggested order: create a patient > create a doctor > `POST /api/mappings/` with their ids > `GET /api/mappings/<patient_id>/`.
- Opening the plain site root (`https://healthcare-backend-e5ud.onrender.com/`) shows a 404. That is expected because this is an API with no home page.

---

## What was built

All APIs from the assignment are implemented as specified.

### 1. Authentication
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register with `name`, `email`, `password` |
| POST | `/api/auth/login/` | Log in with `email`, `password`; returns JWT `access` and `refresh` tokens |

### 2. Patients (authenticated; each user sees only their own patients)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/patients/` | Add a patient |
| GET | `/api/patients/` | List the patients created by the logged-in user |
| GET | `/api/patients/<id>/` | Get one patient |
| PUT | `/api/patients/<id>/` | Update a patient |
| DELETE | `/api/patients/<id>/` | Delete a patient |

### 3. Doctors (authenticated)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/doctors/` | Add a doctor |
| GET | `/api/doctors/` | List all doctors |
| GET | `/api/doctors/<id>/` | Get one doctor |
| PUT | `/api/doctors/<id>/` | Update a doctor (creator only) |
| DELETE | `/api/doctors/<id>/` | Delete a doctor (creator only) |

### 4. Patient-doctor mappings (authenticated)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/mappings/` | Assign a doctor to a patient (`{"patient": 1, "doctor": 1}`) |
| GET | `/api/mappings/` | List all mappings for the user's patients |
| GET | `/api/mappings/<patient_id>/` | All doctors assigned to one patient |
| DELETE | `/api/mappings/<id>/` | Remove a doctor from a patient |

> Note: `GET /api/mappings/<n>/` and `DELETE /api/mappings/<n>/` share one URL shape, as the assignment defines. In the GET, `n` is a **patient id**. In the DELETE, `n` is a **mapping id** (returned when the doctor was assigned).

---

## How it was implemented

**Stack:** Python, Django 6, Django REST Framework, `djangorestframework-simplejwt`, PostgreSQL on Supabase, `psycopg2`, `python-dotenv`, `drf-spectacular` (Swagger), `gunicorn` (production server).

**Project structure** (one Django app per feature):

```
config/      project settings and root URLs
accounts/    register and login (uses Django's built-in User model)
patients/    Patient model, serializer, views, urls
doctors/     Doctor model, serializer, views, urls
mappings/    PatientDoctorMapping model, serializer, views, urls
postman/     importable Postman collection
```

**Design decisions**
- **Django ORM models** define the tables: `Patient`, `Doctor`, and `PatientDoctorMapping` (a join table with a unique constraint, so one doctor can't be assigned to the same patient twice). Migrations create the tables.
- **JWT authentication** with `simplejwt`. Login returns a short-lived access token (60 min) and a refresh token (1 day). `IsAuthenticated` is the default permission for the whole API. Only register and login are open.
- **Serializers** validate all input (field types, age range, allowed gender values, unique doctor email, password strength) and return clear `400` messages.
- **Data isolation:** a user can only see and change their own patients. Another user's patient returns `404`. Doctors are shared and readable by everyone, but only their creator can edit or delete them (`403` otherwise). Mappings can only use the user's own patients.
- **Passwords** are hashed by Django, and are never returned in any response.
- **Environment variables:** the secret key and database credentials come from `.env` (not committed). `.env.example` shows the required keys.
- **Error handling:** consistent JSON errors with the right status codes: `400` validation, `401` missing or bad token, `403` not allowed, `404` not found.

| Status | Meaning here |
|---|---|
| 200 / 201 / 204 | Success / created / deleted |
| 400 | Validation failed (bad data, duplicate email, duplicate mapping) |
| 401 | Missing, invalid or expired token |
| 403 | Logged in, but not allowed (e.g. editing another user's doctor) |
| 404 | Record doesn't exist or isn't yours |

---

## How it was tested

Every endpoint was tested in Postman, covering the success cases and the error cases (validation errors, missing token, duplicates). The collection was also run automatically with Newman against both the local server and the live deployment: **22 requests, all returning the expected status codes.**

### Screenshots (Postman)

**Register a user:** `POST /api/auth/register/` returns `201 Created`
![Register](Postman_screenshots/Screenshot%202026-12-19%20123439.jpg)

**Add a patient:** `POST /api/patients/` returns `201 Created`
![Add patient](Postman_screenshots/Screenshot%202026-12-19%20124413.jpg)

**List patients:** `GET /api/patients/` returns only the logged-in user's patients
![List patients](Postman_screenshots/Screenshot%202026-12-19%20124544.jpg)

**Get one patient:** `GET /api/patients/<id>/`
![Get patient](Postman_screenshots/Screenshot%202026-12-19%20124622.jpg)

**Update a patient:** `PUT /api/patients/<id>/`
![Update patient](Postman_screenshots/Screenshot%202026-12-19%20124758.jpg)

**Get one doctor:** `GET /api/doctors/<id>/`
![Get doctor](Postman_screenshots/Screenshot%202026-12-19%20125019.jpg)

**Doctors assigned to a patient:** `GET /api/mappings/<patient_id>/`
![Patient's doctors](Postman_screenshots/Screenshot%202026-12-19%20125316.jpg)

---

## Run it locally

Requirements: Python 3.12 or newer and a PostgreSQL database (a free Supabase project works).

```
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
```

Fill in `.env`:

```
DJANGO_SECRET_KEY=any-long-random-string
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=postgres
DB_USER=postgres.<your-project-ref>        # Supabase: use the Session pooler values
DB_PASSWORD=<your database password>
DB_HOST=aws-0-<region>.pooler.supabase.com
DB_PORT=5432
DB_SSLMODE=require                         # use "prefer" for a local PostgreSQL
```

Then:

```
python manage.py migrate
python manage.py runserver
```

- Swagger UI: http://127.0.0.1:8000/api/docs/
- Raw OpenAPI schema: http://127.0.0.1:8000/api/schema/

### Postman collection
Import `postman/Healthcare_Backend.postman_collection.json`. Run the requests in order, or use the Collection Runner: Register > Login (the token is saved automatically) > Patients > Doctors > Mappings > Cleanup. The `base_url` collection variable defaults to `http://127.0.0.1:8000`. Set it to `https://healthcare-backend-e5ud.onrender.com` (no trailing slash, no `/api`) to test the live site. Requests labelled "(expect 400/401)" demonstrate validation and auth errors.

---

## How it was deployed

- **Database:** Supabase (managed PostgreSQL). The app connects through Supabase's **Session pooler** over SSL, so it also works from hosts without IPv6.
- **Hosting:** Render (free web service), created from the [`render.yaml`](render.yaml) blueprint in this repository.
- **Build command:** `pip install -r requirements.txt && python manage.py migrate --noinput`
- **Start command:** `gunicorn config.wsgi`
- **Configuration:** secrets are set as environment variables in Render's dashboard (`DJANGO_SECRET_KEY` is generated by Render, `DJANGO_DEBUG=False`, and the `DB_*` values). Nothing sensitive is stored in the repository. Render's hostname is added to `ALLOWED_HOSTS` automatically.
- **Docs:** Swagger UI is generated from the code by `drf-spectacular`, so it is always in sync with the API.

To deploy your own copy: push the repo to GitHub > Render > **New > Blueprint** > select the repo > enter the four `DB_*` values > deploy.
