# Elektro-Obračun (FastAPI + React)

Minimal monorepo for uploading meter data (CSV/XLSX/ODS), validating it, creating bills, and issuing PDF invoices. Backend: FastAPI/SQLModel/Pandas. Frontend: React (Vite, TS).

## Stack
- Backend: Python 3.12, FastAPI, SQLModel/SQLAlchemy, Pandas, Jinja2, WeasyPrint
- Frontend: React 19, TypeScript, Vite

## Quick Start
### Backend
Create a virtual environment
```
python -m venv .venv
```
Activate the virtual environment
```
source .venv/bin/activate
```
Install the dependencies
```
pip install -r requirements.txt

```
# .env (repo root) example
```
DB_CONNECTION_STRING=your_database_connection_string
FRONTEND_ORIGIN=your_frontend_url
```
Stariting the application
```
uvicorn main:app --reload
# or
fastapi dev main.py
# API: http://localhost:8000
```

### Frontend
Change directory into frontend
```
cd frontend
```
Install the dependencies
```
npm install
```
Create .env
```
# frontend/.env
VITE_DEV_PROXY_TARGET=http://localhost:8000
VITE_API_BASE_URL=/api
```
Start the application
```
npm run dev
# App: http://localhost:5173 (proxies /api → 8000)
```

## Environment Variables
- Backend
  - `DB_CONNECTION_STRING` (e.g., `sqlite:///database.db` or Postgres URI)
  - `FRONTEND_ORIGIN` (CORS allow origin, e.g., `http://localhost:5173`)
- Frontend (Vite exposes only `VITE_`-prefixed vars)
  - `VITE_DEV_PROXY_TARGET` (dev only)
  - `VITE_API_BASE_URL` (default `/api`)

## API (summary)
- Documents: `POST /documents/create` (multipart `document`), `GET /documents/{id}`
- Bills: `POST /bills`, `GET /bills`, `GET /bills/{id}`, `POST /bills/{id}/issue` (PDF)
- Customers: `GET /customers`, `GET /customers/{id}` and the rest of the CRUD

## Docker
Use docker compose. Make sure to have a .env file prepared in the root directory before starting the containers.
```
docker compose up --build
```

## Areas of improvement
- Database migrations
- Sending invoices via email
- Improved logging

## Sources
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLModel](https://sqlmodel.tiangolo.com/)
- [Pandas](https://pandas.pydata.org/)
- [Jinja2](https://jinja.palletsprojects.com/)
- [WeasyPrint](https://weasyprint.org/)
- [React](https://react.dev/)
- [Vite](https://vite.dev/)
- [TypeScript](https://www.typescriptlang.org/)