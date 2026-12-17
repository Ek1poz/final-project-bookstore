# Shelf Exchange SPA

React + Vite + TypeScript frontend for Project A.

## Stack

- React Router for catalog, detail, basket, checkout, auth and profile routes.
- Zustand for authentication and basket state.
- Axios interceptors for JWT access and refresh tokens.
- Tailwind CSS.
- Nginx production image with `/api/` reverse proxy.

## Local development

```powershell
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite server proxies `/api` to
`http://localhost:8001`.

## Docker

The frontend is available at `http://localhost:3000/` in the root Docker Compose
stack:

```powershell
docker compose up --build bookstore-spa
```
