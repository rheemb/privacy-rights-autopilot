# Deployment Guide

The app is a Next.js frontend (`web/`) and a FastAPI backend (`api/`). The live deployment runs on Vercel (frontend) + Render (API) + Supabase Postgres; this guide covers reproducing that setup.

## 1. Database (recommended: Supabase Postgres)

Local development uses SQLite (`api/privacy_route.db`). Hosted platforms have ephemeral filesystems, so use a Postgres/Supabase database for deployment.

1. Create a Supabase project.
2. In the Supabase SQL editor, run `supabase/migrations/0001_init.sql` and `supabase/migrations/0002_widen_registry_website_domain.sql`.
3. Set the API's `DATABASE_URL` to the Postgres connection string using `postgresql+asyncpg://...` (`asyncpg` is already in `requirements.txt`).

> If you deploy with SQLite, the database resets on restart and you must rerun ingest + audit after each deploy.

## 2. Backend (Render Blueprint or Docker)

### Option A — Render Blueprint

1. Push this repo to GitHub.
2. In Render: **New → Blueprint**, select the repo. Render reads `render.yaml`.
3. Set secret env vars when prompted:
   - `DATABASE_URL` — Supabase/Postgres URL
   - `FIREWORKS_API_KEY` — your key (never commit it)
   - `CORS_ORIGINS` — optional comma-separated origins if you call the API directly from a browser; not needed when the frontend uses the Next.js `/api/*` proxy
4. After the first deploy, open the Render shell and run:
   ```bash
   python scripts/ingest_registry.py
   python scripts/audit_registry.py --concurrency 20
   ```
   The audit takes about 1–2 minutes.

### Option B — Docker

```bash
cd api
docker build -t privacy-rights-autopilot-api .
docker run --env-file .env -p 8000:8000 privacy-rights-autopilot-api
```

Health check: `GET /api/health` (or `/health`).

## 3. Frontend (Vercel)

1. In Vercel: **New Project → Import** the GitHub repo.
2. Root directory: `web`.
3. Framework preset: Next.js (build `npm run build`, output `.next`).
4. Environment variable:
   - `API_URL` = the deployed backend origin, e.g. `https://privacy-rights-autopilot-api.onrender.com`
5. Deploy. The Next.js rewrites proxy `/api/*` to `API_URL`, so the browser uses same-origin requests and SSE streaming.

## 4. Post-deploy checks

- `GET https://<api-host>/api/health` returns `{"status":"ok"}`.
- `GET https://<api-host>/api/registry/summary` shows `audited_brokers: 625`.
- Open the frontend: run a lookup (`walmart.com`), verify SSE agents stream, open `/registry`, mark a request sent, check `/tracker`, export the PDF.

## 5. Secrets and safety

- `api/.env` is gitignored and must never be committed.
- Do not put `FIREWORKS_API_KEY` in frontend environment variables.
- Request-draft details stay in your browser; tracker records (company, request type, dates, optional notes) are stored server-side and scoped to an anonymous browser session. The PDF and tracker notes are user-entered.
