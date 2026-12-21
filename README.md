# Privacy Rights Autopilot

[Live app](https://ca-privacy-rights.vercel.app/) · [California Data Broker Index](https://ca-privacy-rights.vercel.app/registry)

Most companies publish a privacy request channel somewhere — a buried email, a form, a "Your Privacy Choices" toggle. Privacy Rights Autopilot finds it, shows the exact source and wording, and helps you follow through.

## What it does

- **Lookup** — enter a company domain and pick what you want: right to know, delete, correct, or opt out. Agents crawl the site (homepage, footer, privacy policy, policy hubs, sitemap, PDFs) and return a verified route with a verbatim quote, source URL, and checked date. If nothing qualifies, it says so instead of guessing.
- **Draft** — copy-ready CCPA/CPRA or GDPR request letters. You fill in your details in the browser and send through the company's official channel.
- **Track** — mark a request as sent and get the legal deadline clocks (CCPA: 10 business days to acknowledge, 45 days to respond, up to 90 with extension), reply notes, and an escalation draft if a company ignores you.
- **Prove** — every result keeps its evidence and exports to PDF.
- **California Data Broker Index** — all 625 registered data brokers from the 2026 CPPA registry, live-checked for broken or homepage-only rights links, with publishing-health scores, self-reported response metrics, filters, and CSV export.

## Run locally

API:

```powershell
cd api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
.\.venv\Scripts\python.exe scripts\ingest_registry.py
.\.venv\Scripts\python.exe scripts\audit_registry.py --concurrency 20
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Web:

```powershell
cd web
npm install
npm run dev
```

Open `http://localhost:3000`. `FIREWORKS_API_KEY` in `api/.env` is optional — without it, deterministic extraction still works. Set `API_URL` if the frontend should talk to a different API origin.

Tests:

```powershell
cd api
.\.venv\Scripts\python.exe -m pytest -q
cd ..\web
npm run lint
npm run build
```

## Notes

- Personal details in the request draft stay in your browser. Tracker records are stored server-side and scoped to an anonymous browser session.
- General information, not legal advice. The app never submits requests for you.
- API routes: [docs/api.md](docs/api.md)

Built for the Fireworks Ultra-fast Buildathon (Indie track) with OpenCode and Fireworks Nexus Auto.
