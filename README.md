# Address Book API

Production-grade FastAPI application for managing address records.

## Quick Start

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open:

```text
http://127.0.0.1:8000/docs
```

## Features

- Create, update, delete, and list addresses
- Nearby address search using Geopy
- SQLite-backed SQLAlchemy ORM
- Environment-driven configuration with pydantic-settings
- Structured request/response validation with Pydantic
- Consistent JSON error responses
- `/api/v1/health` endpoint
- Docker + docker-compose support
- Pytest coverage for route handlers

## Project Structure

- `app/core/` — settings and logger configuration
- `app/models/` — SQLAlchemy models
- `app/schemas/` — request and response schemas
- `app/routes/` — REST API routes
- `app/services/` — business logic and DB operations
- `app/database.py` — SQLAlchemy engine and session management
- `tests/` — route tests against a test database

## Local Setup

1. Create and activate a virtual environment (Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy configuration:

```powershell
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

4. Update `.env` with your database location:

```env
DATABASE_URL=sqlite:///./addressbook.db
LOG_LEVEL=INFO
```

5. Run the application locally:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

6. Open the Swagger UI in your browser:

```text
http://127.0.0.1:8000/docs
```

7. Run tests:

```bash
pytest
```

## API Endpoints

- `GET /api/v1/health`
- `GET /api/v1/addresses/`
- `GET /api/v1/addresses/{address_id}`
- `POST /api/v1/addresses/`
- `PUT /api/v1/addresses/{address_id}`
- `DELETE /api/v1/addresses/{address_id}`
- `GET /api/v1/addresses/nearby?latitude=...&longitude=...&distance=...`

### Example requests

Create an address:

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/addresses/" \
  -H "Content-Type: application/json" \
  -d '{
    "street": "500 Example Ave",
    "city": "Example City",
    "state": "EX",
    "country": "Exampleland",
    "latitude": 10.0,
    "longitude": 20.0,
    "default": false
  }'
```

List addresses:

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/addresses/" -H "accept: application/json"
```

Get a specific address:

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/addresses/{address_id}" -H "accept: application/json"
```

Search nearby addresses:

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/addresses/nearby?latitude=-90.0&longitude=-180.0&distance=10" -H "accept: application/json"
```

## Testing

```bash
pytest
```

## Docker

Run locally with SQLite:

```bash
docker build -t address-book-api .
```

```bash
docker run --env-file .env -p 8000:8000 address-book-api
```

Optional Docker Compose support is included for PostgreSQL-based deployments.
