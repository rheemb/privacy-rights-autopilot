# Privacy Rights Autopilot

**Fireworks Ultra-fast Buildathon — Indie track (solo).**

**Live demo:** https://rights-autopilot.vercel.app/ (alias: https://privacy-rights-autopilot.vercel.app/)

Find the real privacy route, draft the request, track the legal clock, escalate if ignored, and prove what happened — across any company. Plus a live **California Data Broker Publishing Index** built from the official CPPA registry CSV and live link checks.

> General information, not legal advice. No auto-submit. No server-side identifiers.

## Repository layout

```text
web/                       Next.js 16 + Tailwind 4 + shadcn-style components
  src/app/                 /, /lookup/[id], /registry, /registry/[broker_id], /tracker, /methodology
  src/components/          UI + feature components
  src/lib/                 mock data + helpers
api/                       FastAPI + SQLAlchemy (SQLite dev DB; Supabase/Postgres compatible)
  app/registry/            ingest, audit, score
  app/lookup/              crawler, extract, letters, orchestrator
  app/main.py              API endpoints
  scripts/                 ingest_registry.py, audit_registry.py, run_lookup.py
  tests/                   pytest suite
docs/                      mockups.md, screenshots/
supabase/migrations/       Postgres/Supabase SQL (0001_init.sql generated)
buildathon-final-plan.md   locked final plan
IMPLEMENTATION-TRACKER.md  day-by-day checklist + current status
```

## Quickstart

### API

```powershell
cd api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\ingest_registry.py --file "C:\path\to\registry.csv"
# or omit --file to fetch the live CPPA CSV
.\.venv\Scripts\python.exe scripts\audit_registry.py --concurrency 20
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Web

```powershell
cd web
npm install
npm run dev
# or: npm run build && npm run start -- -p 3000
```

Open `http://localhost:3000`.

## Current status (Dec 15, 2026)

**Done**
- Registry ingest: 625 brokers, 78 columns, 2026 CPPA CSV; metrics computed.
- Full registry audit: 1,250 checks; 374 rights links live, 223 broken, 28 errors, 346 rights-language pages (84s).
- Live **California Data Broker Publishing Index**: stats, filters, CSV export, broker detail with health breakdown and self-reported metrics.
- Live lookup pipeline for one domain: homepage/policy/sitemap crawl, deterministic route extraction, verbatim evidence quotes, confidence, letters, URL verification, registry match, honest failure state.
- **SSE streaming**: `GET /api/lookup/stream` streams agent events + final result; `/lookup/[id]` uses `EventSource` and shows live agent progress.
- **Fireworks Nexus `auto` LLM extraction** (optional; enabled when `FIREWORKS_API_KEY` is set in `api/.env`): structured JSON via httpx + Pydantic validation; every quote must appear verbatim in source text and every email/URL must be sourced from the page.
- **Conflict handling**: company negative sale/share statement vs registry sold-to filing → “Sources disagree” state, official privacy page only, no draft.
- **Saved dated-result fallback**: unverified live requests fall back per-request to the last verified saved result, labeled “Last checked [date]”.
- `/lookup/[id]` wired to live API; `/registry` and `/registry/[broker_id]` wired to live API.
- **Deadline calculator**: CCPA/CPRA ack 10 business days, response 45 days (max 90 with extension), opt-out 15 business days; GDPR 1 month (max 3 with extension); US federal holidays excluded.
- **Tracker**: live requests API (`POST/GET/PATCH /api/requests`, reply, escalation); “Mark as sent” on verified lookup routes; countdown chips, overdue detection, reply notes, mark replied, escalation draft (CPPA/AG or supervisory authority).
- **DROP handoff card** on lookup result; **real PDF export** via `/api/lookup/{id}/export.pdf` (ReportLab).
- 28 unit tests passing (ingest, score, audit, lookup, letters, conflict, saved merge, LLM validation, deadlines, requests, escalation, PDF).
- Web production build passes.

- **Day 4 complete:** 10-domain smoke test (`docs/smoke-test-results.md`), 20-broker audit consistency check (`docs/audit-spot-check.md`), 16/16 HTTP walkthrough (`docs/walkthrough-check.md`), deployment configs (`api/Dockerfile`, `render.yaml`, `docs/deployment.md`), and optional local-only identifier vault (`web/src/components/local-vault.tsx`).
- 28 unit tests passing; ESLint clean; web production build passes. **Code frozen.**
- **Live deployment:** https://rights-autopilot.vercel.app/ (Vercel frontend + Render FastAPI + Supabase Postgres, 625 audited brokers). Tracker records are isolated per browser session.
- **Next (Day 5):** demo video, Nexus dashboard proof, HackerSquad submission.

## API endpoints

- `GET /api/health` (also `/health`)
- `POST /api/lookup` — body `{ "domain": "walmart.com", "requests": ["know", "optout"], "jurisdiction": "CA" }`
- `GET /api/lookup/stream?domain=...&requests=know,optout&jurisdiction=CA` — SSE agent + result events
- `GET /api/lookup/saved?domain=...` — last saved result for a domain
- `GET /api/lookup/{id}`
- `GET /api/lookup/{id}/export.pdf` — PDF report
- `POST /api/requests` — mark a request as sent and compute deadlines
- `GET /api/requests` — list tracked requests with clocks/overdue flags
- `PATCH /api/requests/{id}` — update reply notes/status
- `POST /api/requests/{id}/reply` — mark replied with notes
- `GET /api/requests/{id}/escalation` — follow-up + regulator complaint draft
- `GET /api/registry/summary`
- `GET /api/registry?q=&status=&category=&sold_to=&limit=&offset=`
- `GET /api/registry/{broker_id}`

## Tests

```powershell
cd api
.\.venv\Scripts\python.exe -m pytest -q
```

## Docs

- [Final plan](buildathon-final-plan.md)
- [Implementation tracker](IMPLEMENTATION-TRACKER.md)
- [UI mockups & flow](docs/mockups.md)
