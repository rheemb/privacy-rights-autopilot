# Privacy Rights Autopilot

**Fireworks Ultra-fast Buildathon — Indie track (solo).**

**Live demo:** https://rights-autopilot.vercel.app/ (alias: https://privacy-rights-autopilot.vercel.app/)

Privacy Rights Autopilot helps consumers find verified privacy request channels, draft requests, and track response deadlines — across any company. It also publishes a live **California Data Broker Publishing Index** built from the official CPPA registry CSV and live link checks.

> General information, not legal advice. No auto-submit. Personal details entered in the request draft stay in your browser. Tracker records are stored server-side and scoped to an anonymous browser session.

## What it does

- **Find a route:** parallel agents crawl a company's homepage, footer, privacy policy, sitemap, PDFs, and archived pages, then extract published privacy channels with verbatim quotes, source URLs, and checked dates. If nothing qualifies, it says so instead of guessing.
- **Draft and track:** copy-ready CCPA/CPRA or GDPR request letters with placeholders (filled locally in your browser), "Mark as sent", a deadline tracker with CCPA/GDPR clocks, reply notes, and escalation drafts (CPPA/AG complaint or supervisory authority).
- **Publishing index:** all 625 brokers from the 2026 California Data Broker Registry, live-checked (websites + published rights URLs), with a transparent publishing-health score, self-reported response metrics, filters, CSV export, and a DROP handoff card.
- **Evidence:** every route carries its source, quote, and checked date; results can be exported as a PDF. Conflicts between a company's statement and its registry filing are flagged as "Sources disagree" with no draft.
- **Fireworks Nexus `auto`:** when a request type is still unverified after deterministic extraction, the lookup pipeline calls Fireworks Nexus `auto` for structured extraction; every candidate must pass verbatim quote/source validation. Deterministic extraction remains the primary path and fallback.

## Quick walkthrough (walmart.com)

1. Open the live demo (or `http://localhost:3000`).
2. Enter `walmart.com`, keep **Right to know** and **Opt out of sale/share** checked, choose **California (CCPA/CPRA)**, and click **Find my privacy route**.
3. Watch the agent cards stream in. The **Right to know** card shows `globalprivacy@wal-mart.com` with the verbatim quote, source URL, and checked date. The **Opt out** card shows the "Your Privacy Choices" link and steps.
4. Open **Copy-ready request letter** to preview the draft; click **Mark as sent** and open **Tracker** to see the CCPA clocks (10 business days to acknowledge, 45 days to respond, max 90 with extension).
5. Open **Registry** to explore the 625 live-checked brokers and a broker's publishing-health breakdown. Try `example.com` to see the honest "Could not verify" state.

## How this uses Fireworks Nexus

- Built in **OpenCode connected to Fireworks Nexus Auto**.
- **One concrete build task:** the registry audit worker (`api/app/registry/audit.py`, `api/scripts/audit_registry.py`) — an async Python pipeline that live-checks all 625 brokers (1,250 URLs), follows redirects, parses HTML/PDF, and computes publishing-health scores in about 84 seconds.
- **Runtime:** the lookup pipeline calls Fireworks Nexus `auto` for structured extraction with strict quote validation. Set `FIREWORKS_API_KEY` in `api/.env` (gitignored; never commit it).

## Repository layout

```text
web/                       Next.js 16 + Tailwind 4 + shadcn-style components
  src/app/                 /, /lookup/[id], /registry, /registry/[broker_id], /tracker, /methodology
  src/components/          UI + feature components
  src/lib/                 session id, mock data, helpers
api/                       FastAPI + SQLAlchemy (SQLite dev DB; Supabase/Postgres compatible)
  app/registry/            ingest, audit, score
  app/lookup/              crawler, extract, llm, letters, orchestrator
  app/deadlines/           CCPA/GDPR clock calculator
  app/requests/            tracker service + escalation drafts
  app/export_pdf.py        PDF report builder
  scripts/                 ingest_registry.py, audit_registry.py, run_lookup.py, smoke_domains.py
  tests/                   pytest suite
supabase/migrations/       Postgres/Supabase SQL
docs/                      API reference, deployment guide, mockups, screenshots
```

## Quickstart

### API

```powershell
cd api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\ingest_registry.py          # fetches the live CPPA CSV (or pass --file)
.\.venv\Scripts\python.exe scripts\audit_registry.py --concurrency 20
# optional: copy .env.example to .env and add FIREWORKS_API_KEY for LLM extraction
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The registry ingest and audit take about 1–2 minutes; the audit checks 1,250 URLs.

### Web

```powershell
cd web
npm install
npm run dev
# or: npm run build && npm run start -- -p 3000
```

Open `http://localhost:3000`. Next.js rewrites `/api/*` to `API_URL` (default `http://127.0.0.1:8000`); set `API_URL` for hosted deployments (see `docs/deployment.md`).

### Tests

```powershell
cd api
.\.venv\Scripts\python.exe -m pytest -q
cd ..\web
npm run lint
npm run build
```

The API suite covers registry ingest, publishing-health scoring, audit text extraction, lookup extraction, LLM quote validation, conflicts, saved fallback, deadline clocks, tracker requests, escalation drafts, and PDF export.

## Docs

- [API reference](docs/api.md)
- [Deployment guide](docs/deployment.md)
- [UI mockups & flow](docs/mockups.md)
- [Live demo](https://rights-autopilot.vercel.app/)
