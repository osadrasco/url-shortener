# URL Shortener (FastAPI + SQLite)

A simple URL shortener with:

- **FastAPI** backend
- **SQLite** persistence (no external DB)
- Redirects with **HTTP 307**
- Click tracking + stats endpoint
- Single-file frontend (`static/index.html`) with embedded CSS/JS
- Docker + docker-compose

## Quickstart (local)

### 1) Install dependencies

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

### 2) Run the app

```bash
export BASE_URL=http://localhost:8080
export DB_URL=sqlite:///./data/app.db

uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Open: http://localhost:8080

## API

### POST `/api/shorten`

Request:

```json
{ "url": "https://example.com" }
```

Response:

```json
{ "short_code": "abc123", "short_url": "http://localhost:8080/abc123" }
```

### GET `/{short_code}`

Redirects (HTTP 307) to the original URL and increments click count.

### GET `/api/stats/{short_code}`

Returns click count + creation timestamp.

## Tests

```bash
python -m pytest
```

## Docker

Build & run with compose:

```bash
docker compose up --build
```

Then open: http://localhost:8080

Data is persisted to `./data` via a volume.

## Notes

- Duplicate URLs return the existing short code.
- URL validation is handled via Pydantic's `HttpUrl`.
