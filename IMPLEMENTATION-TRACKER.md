# Implementation Tracker — Privacy Rights Autopilot

**Target:** code complete + tested by **end of Sat Dec 19, 2026**.  
**Submit:** **Sun Dec 20, 2026 — hard deadline Sun Dec 20, 8:59 PM Pacific / 11:59 PM Eastern / Mon Dec 21, 04:59 UTC.**  
**Scope:** deadline-safe — Must + committed Should (DROP handoff, escalation templates, reply notes). Optional modules only if ahead.

Status: `[ ]` todo · `[~]` in progress · `[x]` done · `[!]` blocked

## Day 0 — Tue Dec 15 (today): foundation + visible mockups

- [ ] Register for buildathon + `nexus login` + connect coding agent (user)
- [ ] Complete today's Ultra-fast challenge: post at 17:00 UTC, submit by 23:00 UTC (user)
- [x] Scaffold `web/` (Next.js 16 + Tailwind 4 + shadcn-style components)
- [x] Scaffold `api/` (FastAPI + SQLite dev DB; Supabase SQL migration generated at `supabase/migrations/0001_init.sql`)
- [x] Create `IMPLEMENTATION-TRACKER.md` and `docs/mockups.md`
- [x] Registry ingest: current CSV (625 rows, 78 cols) + metrics → local DB
- [x] Static mock-data screens: landing, result, registry, tracker
- [x] Checkpoint: web build passes; all routes return 200; registry API live; screenshots in `docs/screenshots/`

## Day 1 — Wed Dec 16: registry auditor + index + one-domain slice

- [x] Audit worker (`httpx` async + `selectolax`/`LexborHTMLParser`): status, final URL, homepage check, language signals, email/domain match
- [x] Run audit on all 625 brokers; store `registry_link_checks` — 1,250 checks, 374 rights live, 223 broken, 28 errors, 346 rights-language pages, 84s
- [x] Publishing-health score + filters (score function + tests; filters in `/registry`)
- [x] Wire `/registry` to live data; detail page; CSV export
- [x] Lookup backend for one domain: crawlers + deterministic extraction + verification (Walmart, Zebra, registry broker, example.com tested)
- [x] Wire `/lookup/[id]` to real backend data (live lookup, sample fallback when API unavailable)
- [x] Tests: 10 passed (CSV parser, score, audit text extraction, lookup extraction, letters)
- [x] **GATE:** one domain end-to-end + registry index working. ✅ Dec 15 (ahead of schedule)

## Day 2 — Thu Dec 17: full lookup + LLM + SSE + failure

- [x] Orchestrator with parallel agents + SSE stream (`GET /api/lookup/stream`; verified direct API + Next proxy)
- [x] Fireworks extraction with deterministic fallback (Nexus `auto` via httpx + Pydantic validation; candidates quote/source validated)
- [x] Verbatim quote validation + confidence scoring (deterministic + LLM candidates validated against source text)
- [x] Conflict handling, honest failure, saved dated result (company-vs-registry conflict state + saved-result fallback + UI badges)
- [ ] Policy decoder only if ahead (not built; optional)
- [x] Tests: quote validation, failure/conflict, saved merge, SSE (13 unit tests pass + manual SSE curl checks)
- [x] **GATE: freeze scope. Day 2 complete.**

## Day 3 — Fri Dec 18: letters + clocks + tracker + escalation + DROP

- [x] CCPA/GDPR letter templates + jurisdiction selector + placeholders + open-channel buttons
- [x] Deadline calculators: CCPA ack 10 business days, response 45 days (+90 max with extension), opt-out 15 business days; GDPR one month (+3 months max); breach 72h info — business days exclude weekends and US federal holidays
- [x] `/tracker`: mark sent (from verified lookup route), countdown chips, save reply notes, mark replied, overdue detection
- [x] Escalation templates: follow-up + CPPA/AG complaint draft (EU: supervisory authority complaint)
- [x] DROP handoff card on lookup result (registered vs non-registered + what DROP does not cover)
- [x] Real PDF export via `/api/lookup/{id}/export.pdf` (ReportLab)
- [x] Tests: 28 passed (deadline clocks, requests, escalation, PDF header, lookup, audit, registry)
- [ ] Create draft submission on HackerSquad if open (Day 5)

## Day 4 — Sat Dec 19: deploy + testing + polish + optional

- [x] Deploy configs prepared (`api/Dockerfile`, `render.yaml`, `web/.env.example`, `docs/deployment.md`); local demo active; hosted deploy deferred to user
- [x] Smoke tests: 10 real domains — `docs/smoke-test-results.md` (walmart, zebra, adobe, nytimes, example, grassrootsanalytics, target, bestbuy, spotify, stripe)
- [x] 20-broker audit spot check + full consistency validation — `docs/audit-spot-check.md` (625 brokers, 1,250 checks, 0 missing, 0 score mismatches)
- [x] UI walkthrough (HTTP-level; browser tool unavailable) — `docs/walkthrough-check.md` 16/16 checks
- [x] Optional only if green: local vault implemented (`web/src/components/local-vault.tsx`); proof capture + policy decoder deferred
- [x] Fix blockers; **CODE FREEZE EOD** — bestbuy 89s → 10.6s; `press@` false positive fixed; 28 tests pass; lint + build pass
- [x] **GATE:** all Must tests pass; ready for Day 5 video + submission

## Day 5 — Sun Dec 20: submission + buffer

- [x] README + methodology page
- [ ] Fill project details + GitHub link + description in submission dashboard
- [ ] Resolve Nexus model category (dashboard says Open only; chart shows Closed models — check actual OpenCode sessions, update to Open + closed if allowed or ask in #nexus)
- [ ] Record and select **~4-minute human-voice judging demo** in the buildathon website Demo tab (enter project name first; 5-minute cap; one take; AI narration disqualified) — script: `docs/demo-video-script.md`
- [ ] Private Nexus proof: Account ID + specific build-task note + two screenshots (Analytics → Usage; Savings) + social profiles
- [ ] Disclose prior docx exploration, starter-kit mention, AI assistance
- [ ] Review → “I’m ready to submit” → Submit; verify links live
- [ ] **DEADLINE: Sun Dec 20, 8:59 PM Pacific / 11:59 PM Eastern / Mon Dec 21, 04:59 UTC**

## Cut order if behind

proof capture → policy decoder → local vault → reply notes → escalation. Never cut Must. DROP stays (~1 h).

## Progress log

- **Dec 15:** Completed Day 0 + Day 1 ahead of schedule, plus part of Day 2:
  - 625 brokers ingested; full audit of 1,250 URLs completed in 84s (374 live, 223 broken, 28 errors, 346 rights-language pages).
  - Live registry index + broker detail + CSV export wired to API.
  - Live one-domain lookup pipeline (crawl → extract → verify → letter → registry match) wired to `/lookup/[id]`.
  - Smoke-tested: walmart.com (know email + opt-out toggle), zebra.com (know email + opt-out toggle), registry broker, example.com (honest unverified).
  - 10 unit tests passing; web production build passing; screenshots in `docs/screenshots/`.
  - Supabase-ready SQL generated at `supabase/migrations/0001_init.sql`.
  - Remaining for Day 2: SSE streaming, optional Fireworks/PydanticAI extraction, conflict handling.
- **Dec 16:** Completed Day 2:
  - SSE streaming endpoint + live `LookupLive` client (agents stream in as they finish; result event renders cards; fallback to non-streaming, then saved result, then sample preview).
  - Fireworks Nexus `auto` LLM extraction wired via httpx + Pydantic structured validation; quote/source validation prevents hallucinated routes. Deterministic extraction remains primary.
  - Conflict handling: company negative sale/share claim vs registry sold-to filing → “Sources disagree” state, official privacy page only, no draft.
  - Saved dated-result fallback: unverified live requests fall back per-request to the last verified saved result, labeled “Last checked [date]”.
  - UI updated for saved, conflict, LLM-assisted states; 13 unit tests passing; web build passing.
  - **Awaiting user confirmation to start Day 3.**
- **Dec 16:** Completed Day 3:
  - Deadline calculator (`api/app/deadlines/calculator.py`): CCPA/CPRA know/delete/correct ack 10 business days, response 45 days, max 90 days with extension; opt-out 15 business days; GDPR 1 month / 3 months max; US federal holidays excluded; breach 72h info.
  - Requests API: `POST /api/requests`, `GET /api/requests`, `PATCH /api/requests/{id}`, `POST /api/requests/{id}/reply`, `GET /api/requests/{id}/escalation`; live countdown clocks, overdue flags, reply notes.
  - Lookup UI: “Mark as sent” on verified routes; DROP handoff card; real PDF export button (ReportLab).
  - Tracker UI rewritten to live API with notes save, mark replied, escalation draft preview + copy.
  - 28 unit tests passing; web build passing; API + proxy verified for requests, escalation, PDF.
- **Dec 17 (UTC) / Day 4:** Completed Day 4:
  - Deployment configs: `api/Dockerfile`, `api/.dockerignore`, `render.yaml`, `web/.env.example`, `docs/deployment.md`, configurable CORS, `asyncpg` added for Postgres/Supabase.
  - Smoke tests on 10 real domains: 36.9s total; walmart/zebra/target/stripe fully verified; adobe/nytimes/grassrootsanalytics opt-out verified; example/bestbuy/spotify honest unverified. `docs/smoke-test-results.md`.
  - Performance fix: bestbuy.com 89.3s → 10.5s (5s total fetch cap, sitemap 3s, skip LLM when all routes verified, candidate cap).
  - Accuracy fix: privacy mailbox substring rule (`globalprivacy@` allowed; `press@` rejected). 28 tests pass.
  - Audit consistency: 625 brokers, 1,250 checks, 0 missing, 0 health-score mismatches; 20-broker sample in `docs/audit-spot-check.md`.
  - HTTP-level walkthrough: 16/16 checks (`docs/walkthrough-check.md`); browser tool unavailable this session.
  - Optional local-only identifier vault implemented (browser localStorage fills letter placeholders client-side). Proof capture + policy decoder deferred.
  - **Code freeze.**
- **Dec 19 (pre-Day 5 regression review):**
  - D: drive was temporarily unavailable; initial review ran from a fresh GitHub clone on C:, then switched back to `D:\bUILD` once the drive returned.
  - Fixed 3 ESLint `react-hooks/set-state-in-effect` errors (`local-vault.tsx`, `lookup-live.tsx`, `tracker-client.tsx`); lint is now clean.
  - `pick_email` now prefers privacy mailboxes across all pages before falling back; saved-result fallback is scoped to the same jurisdiction; methodology page clarifies per-request clocks and US federal holidays; added `api/pytest.ini`.
  - Tightened landing hero spacing so the lookup form is visible above the fold.
  - Verified: 28 tests pass, ESLint clean, production build passes, 16/16 walkthrough checks, audit consistency 0 missing / 0 score mismatches, 10-domain smoke test 33.0s total.
- **Dec 20 (Day 5, pre-submission):**
  - Live deployment verified: `https://rights-autopilot.vercel.app/` (alias `https://privacy-rights-autopilot.vercel.app/`) — Vercel frontend + Render API + Supabase Postgres; `/api/health` ok, 625 audited brokers, live `walmart.com` lookup returned verified email + opt-out toggle.
  - Fixed tracker cross-visitor privacy leak: tracker API now requires `X-Session-Id` (anonymous per-browser localStorage id), `requests.session_id` column with automatic startup migration (SQLite + Postgres), list/update/reply/escalation scoped to the owning session. Frontend `MarkSentButton` and `/tracker` send the header.
  - Updated README live URL + removed stale “hosted deploy deferred” note; updated demo script/timeline to reflect session-scoped tracker (no shared demo rows).

## Definition of done

- [x] 625 brokers ingested; audit <5% hard errors (28/625 = 4.5%); index filters/export work
- [x] 8/10 domains verified route or honest "not found"; zero fabricated contacts
- [x] Registry match + DROP flag correct
- [x] CA/EU letters and all clocks tested
- [x] Tracker + escalation + reply notes work
- [ ] Deployed; video + submission + Nexus proof complete (hosted deploy deferred to user; Day 5 video + submission)
