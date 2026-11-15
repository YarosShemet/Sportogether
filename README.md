# Sportogether

Find people to watch sports with in bars and pubs near you.
Pick a sport, give your location, get upcoming watch parties sorted by distance, join one.

## Run locally (Windows)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\uvicorn sportogether.main:create_app --factory --reload
```

Open http://127.0.0.1:8000/docs.

## API

| Method | Path | What |
|---|---|---|
| GET | `/health` | liveness check |
| GET | `/sports` | available sports |
| POST | `/venues` | add a bar/pub (name, address, latitude, longitude) |
| GET | `/venues/{id}` | one venue |
| POST | `/watch-parties` | add a watch party (venue_id, sport, title, starts_at with timezone, capacity) |
| GET | `/watch-parties?lat=&lon=&radius_km=&sport=` | upcoming parties nearby, closest first |
| POST | `/watch-parties/{id}/join` | join (`409` when full) |

## Tests

```powershell
.venv\Scripts\python -m pytest              # all, with coverage (fails under 85%)
.venv\Scripts\python -m pytest -m unit --no-cov         # fast, no database
.venv\Scripts\python -m pytest -m integration --no-cov  # a subset can't meet the 85% gate
```

## CI/CD

`.github/workflows/ci.yml` on every push/PR: ruff lint + format check, pytest on Python 3.12 and 3.13.
On push to `main` after both pass: Docker image pushed to `ghcr.io/<owner>/<repo>:latest` and `:sha-…`.

Run the image:

```powershell
docker run -p 8000:8000 -v sportogether-data:/data ghcr.io/<owner>/<repo>:latest
```

Configuration: `SPORTOGETHER_DATABASE_URL` (default `sqlite:///./sportogether.db`).

## Code knowledge graph (optional, for Claude Code)

```powershell
.venv\Scripts\python -m pip install code-review-graph
.venv\Scripts\code-review-graph install --platform claude-code   # writes .mcp.json (git-ignored)
.venv\Scripts\code-review-graph build
```

## Roadmap

1. ✅ MVP: venues, watch parties, geo search, join
2. Users + JWT auth
3. PostgreSQL + Alembic migrations (Postgres service container in CI)
4. Deploy (CD to Render / Fly.io)
5. Frontend with a map
