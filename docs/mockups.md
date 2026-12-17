# UI Mockups & Flow — Privacy Rights Autopilot

Captured Dec 15, 2026 from the local Next.js app (`web/`) with the FastAPI registry API running (`api/`).

## Screenshots

### 1. Landing / lookup

![Landing page](screenshots/01-landing.jpeg)

- Hero + trust chips (`CCPA/CPRA`, `GDPR templates`, `Evidence-backed`, `No auto-submit`).
- `LookupForm`: domain, request-type checkboxes, jurisdiction selector.
- Registry teaser stats from the live 2026 CPPA CSV: 625 brokers, 166 rights links pointing to homepage, 46 high self-reported denial, 8 slow self-reported response.

### 2. Lookup result (sample data preview)

![Lookup result](screenshots/02-result.jpeg)

- Per-agent status strip with latency.
- One card per request type: route type, confidence, copy/open actions, verbatim evidence quote, source URL, checked date.
- Honest failure state for unverified requests (no draft shown).
- Registry card: registered broker, publishing-health meter, self-reported metrics, DROP/DROP handoff link.
- Evidence trail with source links.

### 3. California Data Broker Publishing Index (live data)

![Registry index](screenshots/03-registry.jpeg)

- Stat cards from the live 2026 registry CSV.
- Search, status, data-category, and sold-to filters.
- Table: broker, rights URL status, publishing health, self-reported fulfillment/denial/median days.
- Export CSV button (client-side, filtered rows).

### 4. Tracker

![Tracker](screenshots/04-tracker.jpeg)

- Request cards with countdown chips (ack, response, opt-out).
- Reply notes textarea.
- Overdue state with escalation draft preview and copy button.

## UI ↔ backend flow

```text
Browser (Next.js)
  │ POST /api/lookup {domain, requests, jurisdiction}
  ▼
Next.js route handler ──► FastAPI POST /api/lookup
                              │
                              ├─ insert lookups row (queued)
                              ├─ start orchestrator (asyncio)
                              │    ├─ home_crawl ───────┐
                              │    ├─ policy_crawl ─────┤
                              │    ├─ sitemap ──────────┤──► evidence rows
                              │    ├─ wayback ──────────┤
                              │    ├─ registry_match ───┤──► registry rows
                              │    ├─ extract (LLM) ────┤
                              │    ├─ verify ───────────┤
                              │    └─ draft_letter ─────┘
                              │
                              ├─ publish SSE events ──► Browser EventSource
                              └─ update lookups result rows
```

## Registry batch flow

```text
CPPA CSV (current + prior)
  → ingest.py → registry_brokers + registry_metrics
  → audit.py (httpx async, 20 concurrency) → registry_link_checks
  → score.py → publishing health
  → /registry + per-company match
```

## Tracker flow

```text
Mark sent → deadlines/ccpa.py | gdpr.py → requests rows
  → /tracker countdowns
  → if overdue → escalation template → copy/download
```

## Live implementation screenshots (Dec 15)

### 5. Live lookup result — walmart.com

![Live lookup result](screenshots/05-live-result-walmart.jpeg)

- `POST /api/lookup` ran the real pipeline in ~2.6s.
- Right to know: verified email `globalprivacy@wal-mart.com` (medium confidence) with verbatim evidence from Walmart's privacy page.
- Opt out: verified toggle `https://www.walmart.com/privacyrequest` (high confidence) with quoted footer link.
- Registry: not matched in the 2026 CPPA registry (with the “absence ≠ non-compliance” note).

### 6. Registry index after full audit

![Live registry after audit](screenshots/06-live-registry.jpeg)

- 625 brokers audited; 625 live-checked.
- 374 rights links live, 223 broken, 28 errors; 346 rights pages with consumer-rights language.

### 7. Broker detail after audit

![Broker detail](screenshots/07-broker-detail.jpeg)

- Publishing-health breakdown (100/100 for 01Advertising Inc.).
- Self-reported request metrics and live-check evidence.

## Current implementation status (Dec 15)

- `web/`: Next.js 16 + Tailwind 4 + shadcn-style components; pages for landing, live lookup result, registry index, broker detail, tracker, methodology.
- `api/`: FastAPI + SQLAlchemy/SQLite dev DB; registry ingest for 2026 CSV (625 rows, 78 columns); full registry audit (1,250 checks); live lookup orchestrator with deterministic extraction, evidence quotes, confidence, letters, and verification.
- Registry index and broker detail are wired to the live API via a Next.js `/api/*` rewrite.
- `/lookup/[id]` now calls `POST /api/lookup` live and falls back to sample data only if the API is unreachable.
- Day 2 complete: SSE streaming (`/api/lookup/stream`), Fireworks Nexus `auto` LLM extraction with quote/source validation, conflict state, and saved dated-result fallback are wired into the live lookup UI.
- Day 3 complete: deadline calculator, live tracker API/UI, “Mark as sent”, reply notes, escalation drafts, DROP handoff card, and real PDF export (`/api/lookup/{id}/export.pdf`).
- Sample PDF report: [sample-lookup-report.pdf](sample-lookup-report.pdf).
- Day 4 complete: 10-domain smoke tests (`docs/smoke-test-results.md`), audit consistency check (`docs/audit-spot-check.md`), 16/16 HTTP walkthrough (`docs/walkthrough-check.md`), deployment configs (`docs/deployment.md`), and local-only identifier vault. Code frozen.
- Next (Day 5): demo video, methodology, Nexus proof, HackerSquad submission.
