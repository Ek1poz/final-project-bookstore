# Project B - Warehouse

Project B is an inventory and reservation microservice built with Django 4.2.
It manages warehouses, stock records, and idempotent 30-minute reservations.

## API

- `POST /api/auth/token/`
- `GET /api/stock/?sku=BOOK-1`
- `POST /api/reservations/reserve/`
- `POST /api/reservations/confirm/`
- `POST /api/reservations/release/`
- `GET /api/stock/analytics/`
- Swagger: `/api/docs/`
- Health: `/health/`

Server-to-server reservation calls use:

```text
X-Service-Token: <WAREHOUSE_SERVICE_TOKEN>
X-Request-ID: <unique request id>
Idempotency-Key: <purchase reference>
```

Admin: `http://localhost:8002/admin/`
Swagger: `http://localhost:8002/api/docs/`

## Run

```powershell
copy .env.example .env
py -3.12 -m pip install -r requirements-dev.txt
python manage.py migrate
python manage.py runserver 8002
```

The Docker Compose stack starts PostgreSQL, Redis, Celery, NGINX and Gunicorn.

## Tests

```powershell
$env:USE_SQLITE="true"
python -m pytest
```
