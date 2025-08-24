# ClarityCheck-like Breach Search App

Modular web app to check if an email/username/phone appeared in known breaches.

## Stack
- Backend: Flask, SQLAlchemy, Flask-Limiter, Requests
- Frontend: HTML/CSS/JS (vanilla)
- DB: SQLite (file `data.db`)

## Quickstart

1. Create a virtualenv (optional) and install deps:
   ```bash
   pip install -r requirements.txt
   ```
2. Run backend:
   ```bash
   python backend/app.py
   ```
3. Open `frontend/index.html` in your browser. The frontend calls `http://localhost:5000/api`.

### Optional: Have I Been Pwned integration
Set an API key in environment:
- Windows PowerShell:
  ```powershell
  $env:HIBP_API_KEY = "YOUR_KEY"
  ```

When the key is set, the service will query HIBP first; otherwise it uses a simple local fallback and demo breaches from the DB.

## API
- `POST /api/search` -> `{ query: "value" }` returns status and breach details
- `GET /api/breaches` -> list of sample breaches in DB
- `GET /api/stats` -> basic query statistics
- `GET /api/health` -> health check

## Security Notes
- Input validation and basic rate limiting are enabled.
- Use HTTPS in production via a reverse proxy (e.g., Nginx) or a platform that terminates TLS.

## Tests (suggested)
- Unit tests for `SearchController`, `BreachService`, and `ResultFormatter` can be added under `backend/tests/` using `pytest`.
