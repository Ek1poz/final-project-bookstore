# Project A - Bookstore

Project A is the customer-facing Django 4.2 service. It owns the catalog, basket,
user accounts, purchases, HTML interface, and REST API.

## Architecture

```text
Browser/API
    |
    v
Nginx -> Gunicorn -> Django (Project A)
                         | JWT
                         v
                    PostgreSQL A
                         |
                         v
                    Redis + Celery
                         |
                         | REST reservation API
                         v
Nginx -> Gunicorn -> Django (Project B)
                         |
                         v
                    PostgreSQL B
```

Project A calls Project B for stock reservation and confirmation. It uses request
timeouts, idempotency keys, structured logging, and explicit error responses.

## Main features

- Bootstrap server-rendered catalog, basket, checkout and payment pages.
- Register/login/logout, custom reader model, permissions and Django admin.
- Search, pagination, genre filters, async reports and cache invalidation.
- REST API with JWT, basket actions, purchases and Stripe Checkout.
- Celery email, report and expired-session tasks.
- English/Ukrainian language switching.
- React/Vite/TypeScript SPA with Tailwind, Zustand, JWT and axios interceptors.

## Run

```powershell
copy .env.example .env
py -3.12 -m pip install -r requirements-dev.txt
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py runserver
```

Docker: run `docker compose up --build` from the parent directory. Project A is
available at `http://localhost:8001/`; Swagger is at `/api/docs/`.

## API

- `POST /api/auth/token/`
- `POST /api/auth/token/refresh/`
- `GET /api/publications/`
- `GET/POST /api/purchases/`
- `GET /api/basket/`
- `POST /api/basket/add/`
- `POST /api/basket/remove/`
- `POST /api/basket/clear/`

Admin: `http://localhost:8001/admin/`
Swagger: `http://localhost:8001/api/docs/`
Schema: `http://localhost:8001/api/schema/`
Health: `http://localhost:8001/health/`

## Tests

```powershell
$env:USE_SQLITE="true"
python -m pytest
```
