# Healthcare Backend: Architecture and Learning Guide

A REST API built with **Django**, **Django REST Framework (DRF)**, **JWT authentication** and **PostgreSQL (Supabase)**.

---

## 1. What is Django?

Django is a Python **web framework**. A framework gives you the common parts of a backend so you don't build them from scratch:

| Need | What Django gives you |
|---|---|
| Talk to a database | **ORM**: write Python classes instead of SQL |
| Route URLs to code | **URL dispatcher** (`urls.py`) |
| Users and passwords | Built-in `User` model with password hashing |
| Security | Protection against SQL injection, CSRF, XSS, etc. |
| Change the database schema safely | **Migrations** |
| Manage the project | `manage.py` command-line tool |

Django follows the **MTV** pattern (Model, Template, View). It is similar to MVC:

- **Model**: the data (database tables).
- **View**: the logic that handles a request and returns a response.
- **Template**: HTML pages. This project is a JSON API, so we don't use templates.

### What is Django REST Framework (DRF)?
DRF is an add-on library for building APIs. It adds:
- **Serializers**: validate incoming JSON and convert model objects to JSON.
- **APIView**: a view class with one method per HTTP verb (`get`, `post`, `put`, `delete`).
- **Permissions and authentication hooks**.
- **Automatic JSON error responses** (400, 401, 403, 404).

### What is JWT?
A JSON Web Token is a signed string the server gives you after login. You send it on every later request:

```
Authorization: Bearer <access token>
```

The server checks the signature to know who you are. It does not need to store sessions. We use `djangorestframework-simplejwt` for this.

---

## 2. How to use Django (the basics)

```
python -m venv venv                 # isolated Python environment
venv\Scripts\activate               # activate it (Windows)
pip install django djangorestframework djangorestframework-simplejwt psycopg2-binary python-dotenv

django-admin startproject config .  # create the project (settings + root urls)
python manage.py startapp patients  # create an app (one feature area)

python manage.py makemigrations     # write migration files from your models
python manage.py migrate            # apply them to the database (creates tables)
python manage.py runserver          # start the dev server on http://127.0.0.1:8000
python manage.py check              # validate the project configuration
python manage.py shell              # Python shell with Django loaded
```

**Project vs app.** A *project* (`config/`) is the whole website's settings. An *app* is one self-contained feature (`patients/`, `doctors/`, ...). A project contains many apps.

**Typical workflow to add a feature**
1. Define the model in `models.py`.
2. `makemigrations` then `migrate`.
3. Write a serializer in `serializers.py`.
4. Write a view in `views.py`.
5. Connect the URL in `urls.py`.

---

## 3. How we used Django in this project

| Requirement | How we did it |
|---|---|
| Django + DRF | `rest_framework` is in `INSTALLED_APPS`, and views extend `APIView` |
| PostgreSQL | `DATABASES` in `settings.py` uses `django.db.backends.postgresql`, pointed at Supabase |
| Django ORM | Models in `models.py`; queries like `Patient.objects.filter(created_by=request.user)` |
| JWT (simplejwt) | Login returns tokens via `RefreshToken.for_user(user)`. `JWTAuthentication` checks them on each request |
| REST endpoints | 15 endpoints under `/api/` (see section 6) |
| Error handling and validation | Serializer validation, `get_object_or_404`, `PermissionDenied` |
| Environment variables | `python-dotenv` loads `.env`; `settings.py` reads values with `os.environ` / `os.getenv` |

---

## 4. Architecture

### 4.1 Project structure

```
Django_Assignment/
├── manage.py                  # command-line entry point
├── requirements.txt           # Python dependencies
├── .env                       # real secrets (NEVER commit)
├── .env.example               # template of the secrets file (safe to commit)
├── .gitignore                 # files git must ignore
├── README.md                  # setup and endpoint table
├── DOCUMENTATION.md           # this file
├── config/                    # PROJECT package (settings and routing)
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                  # APP: register and login
├── patients/                  # APP: patient CRUD
├── doctors/                   # APP: doctor CRUD
└── mappings/                  # APP: patient-doctor assignments
```

Each app has the same layout:

```
<app>/
├── models.py        # database tables
├── serializers.py   # validation and JSON conversion
├── views.py         # request handling logic
├── urls.py          # URL -> view mapping
├── migrations/      # generated database change history
├── admin.py         # (generated) registers models in Django admin; unused here
├── apps.py          # (generated) app configuration
└── tests.py         # (generated) placeholder for tests
```

`accounts` has no `models.py` content. It uses Django's built-in `User` model.

### 4.2 Layered design

```
Client (Postman / frontend)
        │  HTTP + JSON
        ▼
┌─────────────────────────────┐
│ config/urls.py              │  routes /api/<feature>/ to an app
├─────────────────────────────┤
│ Authentication (JWT)        │  reads the Bearer token -> request.user
├─────────────────────────────┤
│ app urls.py                 │  picks the right view
├─────────────────────────────┤
│ View (APIView)              │  business logic per HTTP method
├─────────────────────────────┤
│ Serializer                  │  validates input / formats output
├─────────────────────────────┤
│ Model (Django ORM)          │  Python objects <-> SQL
└──────────────┬──────────────┘
               ▼
      PostgreSQL on Supabase
```

### 4.3 Database design

```
auth_user (Django built-in)
   │ 1
   │──────────< many  patients_patient   (created_by_id)
   │ 1
   │──────────< many  doctors_doctor     (created_by_id)

patients_patient ──┐
                   ├──< mappings_patientdoctormapping (patient_id, doctor_id)
doctors_doctor  ───┘
```

- A user owns many patients and many doctors (one-to-many via `ForeignKey`).
- Patients and doctors form a many-to-many relationship (a patient can have many doctors, and a doctor many patients). The mapping table implements it.
- A unique constraint on (`patient`, `doctor`) prevents duplicate assignments.

---

## 5. How a request works (step by step)

Example: `POST /api/patients/` with body `{"name":"Bob","age":30,"gender":"male"}` and header `Authorization: Bearer <token>`.

1. **Server receives the request.** Django's `runserver` hands it to the URL system.
2. **Routing.** `config/urls.py` matches the prefix `api/patients/` and uses `include("patients.urls")`. Then `patients/urls.py` matches `""` and selects `PatientListCreateView`.
3. **Authentication.** DRF runs `JWTAuthentication`. It verifies the token's signature and expiry, loads the user, and sets `request.user`. If the token is missing or bad, the response is **401** and the view never runs.
4. **Permission.** The default `IsAuthenticated` confirms the user is logged in.
5. **View method.** Because the HTTP verb is POST, DRF calls `PatientListCreateView.post()`.
6. **Validation.** `PatientSerializer(data=request.data)` is checked with `is_valid(raise_exception=True)`. It enforces field types, `validate_age` (max 150), and `validate_gender`. Any failure returns **400** with details.
7. **Saving.** `serializer.save(created_by=request.user)` turns the data into a `Patient` row via the ORM. Django runs `INSERT INTO patients_patient ...` on Supabase. The owner is set by the server, never by the client.
8. **Response.** `Response(serializer.data, status=201)` is rendered as JSON.

### Authentication flow

```
1. POST /api/auth/register/ {name,email,password}
      -> validate -> create_user (password hashed) -> 201
2. POST /api/auth/login/ {email,password}
      -> look up user, check_password -> RefreshToken.for_user(user)
      -> returns {access, refresh}
3. Every later request: Authorization: Bearer <access>
4. Access token expires after 60 min; refresh token lasts 1 day (settings.py)
```

### Data isolation (security)
- **Patients**: always filtered by `created_by=request.user`. Another user's patient returns **404**, as if it doesn't exist.
- **Doctors**: readable by every logged-in user. Only the creator can edit or delete (otherwise **403**).
- **Mappings**: a user can only assign doctors to their own patients, and only sees mappings for their own patients.

---

## 6. API reference

Send the JWT on everything except register and login.

| Method | URL | Body | Success |
|---|---|---|---|
| POST | `/api/auth/register/` | `name, email, password` | 201 |
| POST | `/api/auth/login/` | `email, password` | 200 + `access`, `refresh` |
| POST | `/api/patients/` | `name, age, gender, address?, medical_history?` | 201 |
| GET | `/api/patients/` | none | 200 (your patients only) |
| GET | `/api/patients/<id>/` | none | 200 |
| PUT | `/api/patients/<id>/` | full patient data | 200 |
| DELETE | `/api/patients/<id>/` | none | 204 |
| POST | `/api/doctors/` | `name, specialization, email, phone?, experience_years?` | 201 |
| GET | `/api/doctors/` | none | 200 (all doctors) |
| GET | `/api/doctors/<id>/` | none | 200 |
| PUT | `/api/doctors/<id>/` | full doctor data | 200 (creator only) |
| DELETE | `/api/doctors/<id>/` | none | 204 (creator only) |
| POST | `/api/mappings/` | `patient, doctor` (ids) | 201 |
| GET | `/api/mappings/` | none | 200 |
| GET | `/api/mappings/<patient_id>/` | none | 200 (doctors of that patient) |
| DELETE | `/api/mappings/<id>/` | none | 204 |

**Error codes used**

| Code | Meaning in this project |
|---|---|
| 400 | Validation failed (bad data, duplicate email, duplicate mapping) |
| 401 | Missing, invalid or expired token |
| 403 | Logged in, but not allowed (editing someone else's doctor) |
| 404 | Record doesn't exist, or isn't yours |

Note: `GET /api/mappings/<n>/` and `DELETE /api/mappings/<n>/` share one URL shape. For GET, `n` is a **patient id**. For DELETE, `n` is a **mapping id**. The HTTP method decides which.

---

## 7. What every file does

### Root
| File | Purpose |
|---|---|
| `manage.py` | Command-line tool for everything (`runserver`, `migrate`, ...) |
| `requirements.txt` | Pinned packages, installed with `pip install -r requirements.txt` |
| `.env` | Real secrets: secret key, database credentials. Ignored by git |
| `.env.example` | Same keys with placeholder values, safe to share |
| `.gitignore` | Tells git to skip `venv/`, `.env`, `__pycache__/` |
| `README.md` | Quick setup and endpoint table |
| `Project_details` | The original assignment instructions |
| `venv/` | The virtual environment (installed packages), not committed |

### `config/` (project configuration)
| File | Purpose |
|---|---|
| `settings.py` | Central configuration: installed apps, database, DRF and JWT settings, secrets from `.env` |
| `urls.py` | Root router: `/api/auth/`, `/api/patients/`, `/api/doctors/`, `/api/mappings/`, `/admin/` |
| `wsgi.py` | Entry point for production web servers (synchronous) |
| `asgi.py` | Entry point for async servers |

Key parts of `settings.py`:
- `load_dotenv()` reads `.env`.
- `INSTALLED_APPS` registers `rest_framework` and our four apps.
- `DATABASES` points to Supabase, with `sslmode=require`.
- `REST_FRAMEWORK` sets JWT authentication, `IsAuthenticated` as the default permission, and JSON-only output.
- `SIMPLE_JWT` sets token lifetimes.

### `accounts/` (register and login)
| File | Purpose |
|---|---|
| `serializers.py` | `RegisterSerializer` (validates email uniqueness and password strength, creates the user with a hashed password), `LoginSerializer` (checks credentials), `UserSerializer` (safe user output) |
| `views.py` | `RegisterView`, `LoginView` (both `AllowAny`); login builds the JWT |
| `urls.py` | `register/`, `login/` |

### `patients/`
| File | Purpose |
|---|---|
| `models.py` | `Patient` table: name, age, gender, address, medical_history, timestamps, `created_by` |
| `serializers.py` | Field list, read-only fields, age and gender validation |
| `views.py` | `PatientListCreateView` (GET list, POST) and `PatientDetailView` (GET, PUT, DELETE), all scoped to the logged-in user |
| `urls.py` | `""` and `"<int:pk>/"` |

### `doctors/`
| File | Purpose |
|---|---|
| `models.py` | `Doctor` table: name, specialization, unique email, phone, experience, timestamps, `created_by` |
| `serializers.py` | Field list and experience validation |
| `views.py` | List/create and detail views; only the creator may modify or delete |
| `urls.py` | `""` and `"<int:pk>/"` |

### `mappings/`
| File | Purpose |
|---|---|
| `models.py` | `PatientDoctorMapping` linking a patient and a doctor, with a unique constraint |
| `serializers.py` | `MappingSerializer` (ownership and duplicate checks), `AssignedDoctorSerializer` (doctor details with the mapping id) |
| `views.py` | Create/list mappings, list a patient's doctors, delete a mapping |
| `urls.py` | `""` and `"<int:pk>/"` |

### Generated files you can ignore
- `migrations/0001_initial.py`: the history of table creation. Commit these.
- `admin.py`, `apps.py`, `tests.py`, `__init__.py`: Django boilerplate; unused or required placeholders.

---

## 8. Key concepts glossary

| Term | Meaning |
|---|---|
| **ORM** | Object-Relational Mapper. Lets you use `Patient.objects.filter(...)` instead of SQL |
| **Model** | A Python class that becomes a database table |
| **Migration** | A file describing a database change; `migrate` applies it |
| **Serializer** | Validates input and converts objects to and from JSON |
| **View** | Code that handles one URL and returns a response |
| **ForeignKey** | A column pointing at a row in another table |
| **`request.user`** | The authenticated user, filled in from the JWT |
| **Environment variable** | A setting kept outside the code (in `.env`) so secrets aren't committed |
| **Bearer token** | The JWT sent in the `Authorization` header |
| **CRUD** | Create, Read, Update, Delete, mapped to POST, GET, PUT, DELETE |

---

## 9. Running and testing

```
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # fill in Supabase details
python manage.py migrate
python manage.py runserver
```

**Testing in Postman**
1. `POST /api/auth/register/` with `{"name":"Alice","email":"a@x.com","password":"StrongPass123"}`.
2. `POST /api/auth/login/`, then copy the `access` token.
3. In the other requests, set **Authorization > Bearer Token** and paste it.
4. Create a patient, create a doctor, then `POST /api/mappings/` with `{"patient": 1, "doctor": 1}`.
5. Try the error cases: no token (401), bad data (400), someone else's record (404).
