# Employee Management & HR Portal

A compact, original learning project with a Flask web interface and a FastAPI REST backend. HR administrators can manage employee accounts and review leave requests. Employees can view their profile and submit leave requests.

## Features
- Admin and employee login with password hashing and signed bearer tokens.
- Role-based API permissions.
- Employee create, list, search, update and delete.
- Leave submission and admin approval/rejection.
- SQLite with SQLAlchemy ORM and Pydantic request validation.
- Flask/Jinja2 pages, Bootstrap 5, CSRF protection and secure session-cookie settings.
- Interactive API documentation at `/docs`.

## Technologies
Python 3.12+, Flask, FastAPI, SQLite, SQLAlchemy, Pydantic v2, Jinja2, Bootstrap 5, Requests, Uvicorn, Pytest.

## Folder structure
```text
employee-management-portal/
  backend/                 FastAPI application, models and routes
  frontend/                Flask app, API client, templates and CSS
  scripts/create_admin.py  Creates the first administrator
  tests/test_api.py        API tests using a separate SQLite database
  .env.example
  requirements.txt
  README.md
```

## Windows PowerShell setup
Open PowerShell in the project folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and replace both secret values with long, random values. Keep `.env` private and do not commit it. For example, generate a value with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Use a different generated value for `SECRET_KEY` and `FLASK_SECRET_KEY`. The sample database URL creates `employee_portal.db` in the project root when commands are run from that folder.

## Create the admin account
With the virtual environment active and `.env` configured:

```powershell
python -m scripts.create_admin
```

Enter a username, email and password when prompted. Public administrator registration is not provided.

## Start FastAPI
Open a PowerShell terminal in the project root:

```powershell
uvicorn backend.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Start Flask
Open a second PowerShell terminal, activate the same virtual environment and run:

```powershell
python -m frontend.app
```

Open http://127.0.0.1:5000. Both apps read the same `DATABASE_URL` from `.env`. Flask sends authenticated HTTP requests to FastAPI using the reusable `frontend/api_client.py` module.

## Run tests
```powershell
pytest -q
```

Tests configure a separate SQLite database (`test_hr_portal.db`) and remove its tables after each test. Do not use the test database for real data.

## API overview
- `POST /api/login`, `GET /api/me`
- `POST /api/employees`, `GET /api/employees`, `GET /api/employees/{employee_id}`
- `PUT /api/employees/{employee_id}`, `DELETE /api/employees/{employee_id}`
- `GET /api/employees/me/profile` (employee self-profile)
- `POST /api/leaves`, `GET /api/leaves`, `PATCH /api/leaves/{leave_id}/status`
- `GET /api/dashboard`

Admin-only operations include employee management, viewing all employees and reviewing leave requests. Employees can access only their own profile and leave requests.

## Notes
This is an educational starter project, not a production HR system. Before production use, add HTTPS, database migrations, audit logging, stronger account lifecycle controls, rate limiting, and a production WSGI/ASGI deployment setup. The built-in Flask development server and FastAPI reload mode are for local development only.
