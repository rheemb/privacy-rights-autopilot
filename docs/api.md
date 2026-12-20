# API Reference

Base URL (local): `http://127.0.0.1:8000`  
Hosted: use the Vercel app's `/api/*` proxy (or the Render API origin directly).

## Health

- `GET /api/health` (also `GET /health`) → `{"status":"ok"}`

## Lookup

- `POST /api/lookup` — body `{ "domain": "walmart.com", "requests": ["know", "optout"], "jurisdiction": "CA" }`; returns the full lookup result (also stored by id).
- `GET /api/lookup/stream?domain=...&requests=know,optout&jurisdiction=CA` — SSE stream: `agent` events, then `result`, then `done`.
- `GET /api/lookup/saved?domain=...` — most recent saved result for a domain.
- `GET /api/lookup/{id}` — stored lookup result.
- `GET /api/lookup/{id}/export.pdf` — PDF report (ReportLab).

Request types: `know`, `delete`, `correct`, `optout`. Jurisdictions: `CA`, `EU`.

## Tracker

Tracker endpoints are scoped to an anonymous browser session. Send the `X-Session-Id` header on every request (the web app generates and stores this in `localStorage`).

- `POST /api/requests` — header `X-Session-Id`; body `{ "lookup_id": "...", "company": "walmart.com", "request_type": "know", "jurisdiction": "CA", "sent_at": "optional ISO datetime" }`; creates the request and computes CCPA/GDPR clocks.
- `GET /api/requests` — header `X-Session-Id`; lists only that session's requests with clocks, overdue flags, and escalation availability.
- `PATCH /api/requests/{id}` — header `X-Session-Id`; body `{ "notes": "...", "status": "sent | replied | closed" }`.
- `POST /api/requests/{id}/reply` — header `X-Session-Id`; body `{ "notes": "..." }`; marks replied.
- `GET /api/requests/{id}/escalation` — header `X-Session-Id`; returns a follow-up + regulator complaint draft.

A missing or overlong `X-Session-Id` returns `400`. Accessing another session's request returns `404`.

## Registry

- `GET /api/registry/summary` — totals: brokers, homepage-only links, bare URLs, email mismatches, high self-reported denial, slow response, audited brokers, broken rights links, last audit timestamp.
- `GET /api/registry?q=&status=&category=&sold_to=&limit=&offset=` — filterable index. `status` values: `broken`, `homepage_only`, `email_mismatch`, `high_denial`, `slow`, `not_checked`.
- `GET /api/registry/{broker_id}` — broker detail with publishing-health subscores, self-reported metrics, and live-check evidence.

## Notes

- `api/app/db.py` auto-creates tables and applies lightweight startup migrations (including `requests.session_id`).
- Self-reported broker metrics come from the CPPA registry filing and are not independently verified.
- General information, not legal advice.
