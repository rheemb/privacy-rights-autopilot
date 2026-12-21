# Privacy Rights Autopilot

Privacy request route finder, CCPA/GDPR deadline tracker, and a live index of California data brokers.

**Live:** https://ca-privacy-rights.vercel.app/ · **Registry:** https://ca-privacy-rights.vercel.app/registry

## Stack

- **Web:** Next.js 16 (App Router), Tailwind CSS 4, TypeScript
- **API:** FastAPI, SQLAlchemy (async), SQLite locally / Supabase Postgres in production
- **Extraction:** deterministic HTML/text extraction by default; Fireworks Nexus `auto` for LLM extraction with quote validation
- **Registry audit:** async `httpx` + `selectolax` + `pymupdf`, 625 brokers / 1,250 URLs

## Features

- Domain lookup for `know`, `delete`, `correct`, and `optout` requests under CCPA/CPRA (`CA`) and GDPR (`EU`)
- Verified routes only: email, web form, or opt-out toggle, each with source URL, verbatim quote, and checked date. Unverified requests return no draft.
- Copy-ready request letters with local-only placeholder filling (no identifiers sent to the API)
- Tracker with CCPA/GDPR deadline clocks, notes, reply status, and escalation drafts
- PDF export of lookup results
- California Data Broker Publishing Index: all 625 brokers from the 2026 CPPA registry CSV, live link checks, publishing-health score, self-reported metrics, filters, CSV export

## Project structure

```text
api/
  app/
    main.py                FastAPI routes
    models.py              SQLAlchemy models
    db.py                  engine/session + startup migrations
    lookup/                crawler, extract, llm, letters, orchestrator
    deadlines/             CCPA/GDPR clock calculator
    requests/              tracker service + escalation drafts
    registry/              ingest, audit, score
    export_pdf.py          ReportLab PDF report
  scripts/                 ingest_registry.py, audit_registry.py, run_lookup.py, smoke_domains.py
  tests/                   pytest suite (30 tests)
web/
  src/app/                 /, /lookup/[id], /registry, /registry/[broker_id], /tracker, /methodology
  src/components/          lookup form, SSE live view, request cards, registry explorer, tracker, carousel
  src/lib/                 session id, helpers
supabase/migrations/       0001_init.sql, 0002_widen_registry_website_domain.sql
docs/                      api.md, deployment.md, audit-spot-check.md, mockups.md
```

## Getting started

Prerequisites: Python 3.11+ and Node.js 20+.

### API

```powershell
cd api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
.\.venv\Scripts\python.exe scripts\ingest_registry.py
.\.venv\Scripts\python.exe scripts\audit_registry.py --concurrency 20
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`ingest_registry.py` pulls the current CPPA data broker CSV; `audit_registry.py` live-checks every broker's website and rights URL (about 1–2 minutes).

Environment variables (`api/.env`):

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite+aiosqlite:///./privacy_route.db` | SQLAlchemy URL; use `postgresql+asyncpg://...` for Postgres |
| `FIREWORKS_API_KEY` | empty | Optional. Enables Nexus LLM extraction; deterministic extraction runs without it |
| `FIREWORKS_MODEL_EXTRACT` / `FIREWORKS_MODEL_DRAFT` | `auto` | Nexus model for extraction / letter drafting |
| `CORS_ORIGINS` | localhost | Only needed if calling the API directly from a browser |

### Web

```powershell
cd web
npm install
npm run dev
```

App runs at `http://localhost:3000`. Next.js rewrites `/api/*` to `API_URL` (default `http://127.0.0.1:8000`).

### Tests

```powershell
cd api
.\.venv\Scripts\python.exe -m pytest -q
cd ..\web
npm run lint
npm run build
```

## API overview

| Method | Path | Notes |
|---|---|---|
| GET | `/api/health` | `{"status":"ok"}` |
| POST | `/api/lookup` | `{domain, requests[], jurisdiction}` |
| GET | `/api/lookup/stream` | SSE: `agent` events, `result`, `done` |
| GET | `/api/lookup/saved?domain=` | Latest saved lookup for a domain |
| GET | `/api/lookup/{id}` | Stored lookup |
| GET | `/api/lookup/{id}/export.pdf` | PDF report |
| POST/GET | `/api/requests` | Tracker; requires `X-Session-Id` |
| PATCH | `/api/requests/{id}` | Update notes/status |
| POST | `/api/requests/{id}/reply` | Mark replied |
| GET | `/api/requests/{id}/escalation` | Follow-up + regulator complaint draft |
| GET | `/api/registry/summary` | Index totals |
| GET | `/api/registry` | Filterable broker index (`q`, `status`, `category`, `sold_to`, `limit`, `offset`) |
| GET | `/api/registry/{broker_id}` | Broker detail + audit evidence |

Full request/response details: [docs/api.md](docs/api.md).

## How it works

1. **Discover** — fetch the homepage, rank privacy links (footer, policy, choices, sitemap), fetch candidates, then follow up to 4 high-signal links from policy hub pages.
2. **Extract** — deterministic term matching over fetched pages builds candidate routes from verbatim sentences and privacy mailboxes. If any requested type is still unverified and `FIREWORKS_API_KEY` is set, Nexus `auto` returns structured candidates; candidates whose quote is not an exact substring of a fetched page are discarded.
3. **Verify** — toggle/form URLs are re-checked over HTTP; conflicts between a company's statement and its CPPA registry filing are flagged with no draft.
4. **Track** — requests are stored with computed deadline dates and scoped to an anonymous `X-Session-Id` from `localStorage`.
5. **Registry** — `audit_registry.py` ingests the CPPA CSV, checks each broker's website and rights URL, and scores publishing health from status codes, link quality, and contact completeness.

## Limitations

- Only reports routes it can verify from fetched pages; sites behind bot protection or JS-only navigation may return unverified.
- PDF notices linked from a site are not parsed by the lookup crawler (the registry audit does parse PDFs).
- Publishing health is a link/contact heuristic; self-reported broker metrics come from filings and are not independently verified.
- Not legal advice. Requests are never auto-submitted.

## Buildathon

Solo Indie entry for the Fireworks Ultra-fast Buildathon (Dec 14–20, 2026). Built from scratch during the event in OpenCode with Fireworks Nexus Auto (open-weights-only). The registry audit worker (`api/scripts/audit_registry.py`) checks 1,250 URLs across 625 brokers in about 84 seconds.
