# Django Microservices Project

This repository contains two independent Django services. `Project_A` owns the
customer-facing bookstore, while `Project_B` owns stock and reservations.
`Homework_10_1_Django` is an example project and is not modified.

## Architecture

```mermaid
flowchart LR
    Browser --> NginxA[Project A Nginx]
    NginxA --> GunicornA[Project A Gunicorn]
    GunicornA --> DjangoA[Bookstore Django]
    DjangoA --> PostgresA[(PostgreSQL A)]
    DjangoA --> RedisA[(Redis A)]
    DjangoA -->|reserve / confirm / release| NginxB[Project B Nginx]
    NginxB --> GunicornB[Project B Gunicorn]
    GunicornB --> DjangoB[Warehouse Django]
    DjangoB --> PostgresB[(PostgreSQL B)]
    DjangoB --> RedisB[(Redis B)]
    CeleryA[Celery A] --> RedisA
    CeleryB[Celery Worker B] --> RedisB
    BeatB[Celery Beat B] --> RedisB
```

| Service | Local URL | Swagger |
|---|---|---|
| Project A | http://localhost:8001 | http://localhost:8001/api/docs/ |
| Project B | http://localhost:8002 | http://localhost:8002/api/docs/ |
| React SPA | http://localhost:3000 | - |

## Main pages

| Page | URL |
|---|---|
| Catalog | http://localhost:8001/ |
| Basket | http://localhost:8001/basket/ |
| Login / Register | http://localhost:8001/accounts/login/, http://localhost:8001/accounts/register/ |
| Reports (staff) | http://localhost:8001/genres/report/ |
| Project A admin | http://localhost:8001/admin/ |
| Project B admin | http://localhost:8002/admin/ |
| Project A schema | http://localhost:8001/api/schema/ |
| Project B schema | http://localhost:8002/api/schema/ |

## Screenshots

### Catalog (English and Ukrainian)

![Catalog](screenshots/catalog.png)
![Catalog in Ukrainian](screenshots/catalog-uk.png)

### Book page

![Book page](screenshots/book-detail.png)

### Basket, checkout and payment

The order reserves the books in Project B, then the payment confirms
the reservation. With `STRIPE_SECRET_KEY` set the **Pay** button opens
Stripe Checkout (test card `4242 4242 4242 4242`, any future date and CVC);
without it the button pays the order in demo mode.

![Basket](screenshots/basket.png)
![Checkout](screenshots/checkout.png)
![Payment](screenshots/payment.png)
![Stripe Checkout](screenshots/stripe-checkout.png)
![Paid order](screenshots/order-paid.png)

### Reports (staff only)

![Low-stock report](screenshots/report.png)

### Django admin

![Admin](screenshots/admin.png)

### Swagger documentation

![Bookstore API](screenshots/swagger-bookstore.png)
![Warehouse API](screenshots/swagger-warehouse.png)

### React SPA

![React SPA](screenshots/react-spa.png)

### Docker Compose

All 13 services running with `docker compose up`.

![Docker Compose](screenshots/docker-compose.png)

## Docker

```powershell
Copy-Item Project_A\.env.example Project_A\.env
Copy-Item Project_B\.env.example Project_B\.env
docker compose up --build
docker compose exec bookstore-web python manage.py seed_roles
docker compose exec bookstore-web python manage.py seed_demo
docker compose exec warehouse-web python manage.py seed_roles
docker compose exec warehouse-web python manage.py seed_demo
docker compose exec bookstore-web python manage.py createsuperuser
docker compose exec warehouse-web python manage.py createsuperuser
```

Stop with `docker compose down`; remove database volumes with
`docker compose down -v`.

## Environment setup

Copy the templates before the first run:

```powershell
Copy-Item .env.example .env
Copy-Item Project_A\.env.example Project_A\.env
Copy-Item Project_B\.env.example Project_B\.env
```

Replace every `replace-me`, `replace-with-*`, Stripe test key, SMTP credential,
Sentry DSN, and service token before production use. Keep real `.env` files out
of Git; they are excluded by `.gitignore`.

## Production deployment

`docker-compose.prod.yml` switches both services to the production settings
(`bookstore.production`, `warehouse.production`: `DEBUG=False`).

1. In `Project_A/.env` and `Project_B/.env` set a long random `SECRET_KEY`,
   `DEBUG=false`, your domain in `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS`
   and `SENTRY_DSN`.
2. Start the stack:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
docker compose exec bookstore-web python manage.py seed_roles
docker compose exec warehouse-web python manage.py seed_roles
```

If the site is served over HTTPS, also set `SECURE_SSL_REDIRECT=true`.

### Deploy to Railway

Live demo: https://gleaming-spirit-production-43f11954.up.railway.app/
(Swagger: `/api/docs/`).

![Bookstore on Railway](screenshots/railway-catalog.png)
![Railway services](screenshots/railway-services.png)

The default command of both Docker images is `railway-start.sh` (Docker
Compose uses its own commands). The script runs migrations, seeds roles,
starts a Celery worker (with beat) in the background and Gunicorn on
Railway's `PORT`. Railway provides HTTPS and the public domain, so NGINX is
not needed there.

1. Create a Railway project and add **two PostgreSQL** databases and
   **one Redis**. Below the databases are called `PostgresA` and `PostgresB`;
   use the names Railway shows on the service cards.
2. Add a service from the GitHub repository, set **Root Directory** to
   `Project_B` (the examples below call this service `warehouse`). Variables:

   ```text
   DJANGO_SETTINGS_MODULE=warehouse.production
   SECRET_KEY=<long random string>
   PORT=8080
   DATABASE_URL=${{PostgresB.DATABASE_URL}}
   REDIS_URL=${{Redis.REDIS_URL}}/1
   CELERY_BROKER_URL=${{Redis.REDIS_URL}}/2
   CELERY_RESULT_BACKEND=${{Redis.REDIS_URL}}/3
   WAREHOUSE_SERVICE_TOKEN=<random token>
   SEED_DEMO_DATA=true
   ```

3. Add one more service from the same repository with **Root Directory**
   `Project_A` and in **Settings → Networking**
   click **Generate Domain** with port `8080`. Variables:

   ```text
   DJANGO_SETTINGS_MODULE=bookstore.production
   SECRET_KEY=<another long random string>
   SECURE_SSL_REDIRECT=true
   PORT=8080
   DATABASE_URL=${{PostgresA.DATABASE_URL}}
   REDIS_URL=${{Redis.REDIS_URL}}/4
   CELERY_BROKER_URL=${{Redis.REDIS_URL}}/5
   CELERY_RESULT_BACKEND=${{Redis.REDIS_URL}}/6
   WAREHOUSE_API_URL=http://${{warehouse.RAILWAY_PRIVATE_DOMAIN}}:8080/api
   WAREHOUSE_SERVICE_TOKEN=<the same token as in warehouse>
   SEED_DEMO_DATA=true
   DJANGO_SUPERUSER_USERNAME=admin
   DJANGO_SUPERUSER_EMAIL=admin@example.com
   DJANGO_SUPERUSER_PASSWORD=<admin password>
   STRIPE_SECRET_KEY=<optional, sk_test_...>
   STRIPE_PUBLISHABLE_KEY=<optional, pk_test_...>
   SENTRY_DSN=<optional>
   ```

4. Deploy. The bookstore is available at the generated
   `https://<name>.up.railway.app` domain, Swagger at `/api/docs/`.
   The warehouse has no public domain: only the bookstore calls it through
   Railway's private network.

## Local tests

```powershell
cd Project_A
Set-Item Env:USE_SQLITE "true"
py -3.12 -m pip install -r requirements-dev.txt
py -3.12 -m pytest

cd ..\Project_B
Set-Item Env:USE_SQLITE "true"
py -3.12 -m pip install -r requirements-dev.txt
py -3.12 -m pytest
```

Coverage is enforced at 70%.

Current local suite sizes:

| Service | Tests | Coverage |
|---|---:|---:|
| Project A | 30 | 88.64% |
| Project B | 15 | 90.47% |

## API authentication

Obtain a JWT with `POST /api/auth/token/` and send
`Authorization: Bearer <access-token>`. Server-to-server warehouse calls use
`X-Service-Token: <WAREHOUSE_SERVICE_TOKEN>`, `X-Request-ID`, and
`Idempotency-Key`.

## CI/CD and monitoring

GitHub Actions tests both services on pushes and pull requests. Set
`SENTRY_DSN` to enable Sentry. Deployment credentials remain environment-specific
and must be supplied by the owner of the target host.
