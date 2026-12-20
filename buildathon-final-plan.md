# Fireworks Ultra-fast Buildathon — Final Project Plan

## 1. Summary

**Working title:** Privacy Rights Autopilot

**One-liner:** Find the real privacy route, draft the request, track the legal clock, escalate if ignored, and prove what happened — across any company. Plus a live **California Data Broker Publishing Index** built from the official CPPA registry CSV and live link checks.

**Track:** Indie · **Team:** solo · **Deadline:** Sun, Dec 20, 8:59 PM Pacific / 11:59 PM Eastern / Mon, Dec 21, 04:59 UTC (submissions open Dec 18).

This plan restores the docx's autopilot scope (find + file + track + enforce + prove) and adds the registry publishing index, while keeping the safety decisions: no auto-submit, request-draft details stay in the browser, tracker records are scoped to an anonymous browser session, honest failure, factual evidence.

## 2. Track and constraints

- **Track:** Indie. **Team:** solo.
- **Build window:** Dec 14–20, 2026. **Submit by:** Sun, Dec 20, 8:59 PM Pacific / 11:59 PM Eastern / Mon, Dec 21, 04:59 UTC. Submissions open Dec 18.
- Start new work during the event. Use Nexus to build; keep private redacted Nexus dashboard proof.
- **Event tasks:** Ultra-fast daily challenges Dec 15–19 (posted 17:00 UTC, submit by 23:00 UTC); Dec 17 office hours/no live sessions; Discord support.
- The starter kit mentioned in the docx is not in `D:\bUILD`; treat it as prior exploration, rebuild during the event, and disclose it in the submission.

## 3. Product definition

**Primary user:** California consumer who wants to exercise privacy rights and cannot find the right route, or wants to know whether a company actually publishes usable rights info.

**Problem:** Rights exist under CCPA/CPRA and GDPR, but the route is buried, missing, or ambiguous. Existing tools are bulk-removal services, fixed catalogs, or enterprise compliance platforms. Registered data brokers publish contact/rights info that is often incomplete or broken.

**Wedge:** any company + evidence-backed route + deadline enforcement + proof + a live publishing-health index of registered brokers. Complement DROP; do not compete with it.

## 4. Scope (deadline-safe, locked)

### Must — the commitment

1. Domain lookup with right-to-know, delete, correct, and opt-out — separate result per request.
2. Parallel crawl: homepage/footer, policy pages, sitemap, PDF, Wayback; verbatim-quote evidence; confidence; honest failure; conflict handling; saved dated result.
3. Registry & Publishing Auditor: ingest current + prior CSVs; live-audit website + rights URL; publishing-health score; per-company card + index filters/export; DROP coverage flag.
4. Letters with jurisdiction selector (CCPA default, GDPR template), placeholders, open-channel buttons, no auto-send.
5. Deadline tracker: CCPA 10 business days ack, 45 days response (+45 extension), 15 business days opt-out; GDPR one month (+2 months); breach 72h info.
6. Evidence export PDF.
7. Submission assets: README, methodology, video, Nexus proof.

### Should — committed, cheap, high-value

8. DROP handoff: DROP link + gap explanation. (~1 h)
9. Escalation templates: missed-deadline follow-up + CPPA/AG complaint draft. (~1–2 h)
10. Simple reply notes: notes textarea on a request; defer full timeline/analytics. (~1 h)

### Optional — only if ahead

11. Proof capture: Playwright screenshot + HAR-lite.
12. Policy decoder: quote-backed summary of collected/sold/retention/missing disclosures.
13. Simple local vault: localStorage identifier checklist; client-side letter fill.

### Stretch — deferred

14. Privacy Choice Check: user-initiated, browser-observable consent consistency check; factual indicators only. See §6.8.
15. Breach paste-assistant: paste notice → extract company/data/date → risk checklist + draft request; no automated matching.
16. Other state registries + prior-year diffs.
17. DPA/DPO lists for GDPR.
18. Past enforcement/news signals.
19. Aggregate response stats with consent.
20. Journalist/regulator export view.

### Won't

Auto-submit; bulk deletion; server-side request-draft identifiers (tracker stores only anonymous session-scoped metadata/notes); automated breach matching at scale; compliance verdicts; server-side selling inferences; scraping others' personal data; vulnerability scanning/exploitation; wrongdoing/vulnerability claims.

## 5. UI/UX design (locked)

### Direction

Calm civic-tech, evidence-first. Slate/blue base, emerald verified, amber indicator, gray not-found, red only for broken links/errors. No alarmist styling. Clear hierarchy, readable text, obvious next action.

### Stack and tokens

- **Stack:** Next.js App Router + Tailwind CSS + shadcn/ui + `lucide-react` + `sonner`.
- **Type:** Geist/Inter for UI; Geist Mono/JetBrains Mono for URLs, emails, quotes, hashes.
- **Colors:** `slate-50` bg, white cards, `slate-900` text, `blue-700` primary, `emerald-600` verified, `amber-600` indicator, `red-600` broken/error, `slate-400` neutral.
- **Shape:** 12px cards, 8px buttons, subtle borders/shadows, 8px grid.
- **Motion:** subtle agent pulse + streaming progress; respect `prefers-reduced-motion`.

### Pages → components

| Page | Key components |
|---|---|
| `/` | Hero, `LookupForm`, `HowItWorks`, `RegistryTeaser`, `StatCard` |
| `/lookup/[id]` | `AgentGrid`, `AgentCard`, `RequestCard`, `RouteBadge`, `ConfidenceBadge`, `EvidenceQuote`, `RegistryCard`, `HealthMeter`, `LetterPanel`, `EvidenceDrawer`, `ConflictCallout`, `NoRouteCard`, `SavedResultBanner` |
| `/registry` | `StatCard` row, `FilterBar`, `DataTable`, `HealthMeter`, `ExportCsvButton` |
| `/registry/[id]` | Identity block, health breakdown, self-reported metrics, live-check evidence, category/sold-to badges, DROP card |
| `/tracker` | `RequestList`, `CountdownChip`, `ReplyNotes`, `EscalationModal` |
| `/methodology` | Sources, scoring formula, clocks, limitations, disclaimers, correction path |

**Shared:** `SiteHeader`, `SiteFooter`, `Container`, `Card`, `Badge`, `StatusPill`, `SourceLink`, `CopyButton`, `OpenLinkButton`, `LocalVaultModal`, `EmptyState`, `ErrorState`, `Skeleton`, `Disclaimer`.

**shadcn primitives:** Button, Card, Badge, Tabs, Dialog, Sheet, Input, Select, Checkbox, Table, Tooltip, Progress, Skeleton, Accordion, Separator, ScrollArea, Sonner.

### States designed explicitly

Streaming, verified, unverified/none, conflict, saved dated result, error, registry match/no match, partial evidence (fallback budget exhausted), empty tracker, overdue tracker. Every state has a clear next action.

### Responsive and accessibility

Mobile: stacked cards, collapsible agent panel, table → cards. Desktop: two-column result + evidence sidebar. Semantic headings, labels, focus rings, `aria-live` for streaming, AA contrast, keyboard dialogs, reduced motion.

### Mockup-first

First 2–3 h after scaffold: build static Next.js + shadcn/ui screens with mock JSON (landing, result, registry, tracker) to lock the look and provide a demo fallback. ASCII wireframes are in Appendix A and will be turned into real screens first.

## 6. Core workflows

### 6.1 Lookup and evidence

Input: domain, request type(s), jurisdiction (CA default, EU).

Parallel agents:
1. Home/footer crawler.
2. Policy crawler (follow privacy links, PDF extraction).
3. Sitemap crawler.
4. Wayback fallback.
5. Registry match.
6. Policy decoder (optional).
7. Route extractor (deterministic + LLM, verbatim quote validation).
8. Route verifier (HTTP status, final URL, content signals, login-wall check).
9. Letter drafter (only if verified written route).
10. Proof capture (optional).

Output per request: route type, value, supports, evidence quote, source URL, checked date, confidence, letter/action. If nothing qualifies: official privacy page + "could not verify." If sources conflict: show official privacy page only; no draft. Never show unconfirmed contacts. If live lookup fails and a dated result exists, show "last checked [date]" with separate status per request.

### 6.2 Registry and Publishing Auditor

- **Ingest:** current + prior CSVs; normalize 78 columns; extract contact fields, data categories, sold-to, regulation flags, request metrics; compute fulfillment/denial/median days.
- **Audit:** for each broker, live-check website + rights URL: status, redirects, final URL, homepage check, rights-language check, email presence, email/domain consistency; store snippet, hash, checked_at.
- **Match:** exact/normalized domain match + fuzzy name fallback; return registry row, latest audit, metrics; label "registry-reported" vs "verified live."
- **Index:** searchable/filterable table; filters for broken link, homepage-only, email mismatch, high self-reported denial, slow response, data category, sold-to, DROP coverage; CSV export; detail drawer with evidence.

### 6.3 Letters and deadlines

- Jurisdiction selector: CA (CCPA/CPRA) default; EU (GDPR) template.
- Letters: right-to-know, delete, correct, opt-out; placeholders for user details; no identifiers sent to server; open email/form channel; copy button.
- Clocks:
  - CCPA/CPRA: confirm receipt 10 business days; respond to know/delete/correct 45 calendar days; extend +45 with notice; opt-out 15 business days.
  - GDPR: one month; extend up to two more months if notified within first month.
  - Breach: regulator 72 hours; individuals without undue delay if high risk (info only).
- Label: general information, not legal advice.

### 6.4 Tracker and escalation

- Mark request sent → compute all clocks → countdown chips.
- If missed: generate follow-up + CPPA/AG complaint draft with user facts; no auto-file.
- Reply notes: simple notes textarea on a request; defer full timeline/analytics; no PII server-side.

### 6.5 DROP handoff

- For registry-matched brokers: show DROP link and explain DROP covers deletion for registered brokers.
- Explain gaps DROP does not cover: non-registered companies, breach follow-ups, missing contacts, deadline enforcement, proof.

### 6.6 Policy decoder (optional if ahead)

- Input: policy text + URL.
- Output: categories collected, sold/shared, third parties, retention, rights, contact, missing/ambiguous disclosures; every item has a verbatim quote + source URL.
- No "grade" or legal verdict; label summary, not advice.

### 6.7 Proof capture and local vault (optional if ahead)

- **Proof capture:** Playwright headless Chromium: full-page screenshot + HAR-lite (request/response URLs, methods, status, types; no bodies). Store with `checked_at`, `source_url`, `content_hash`. Precompute for demo domains; live lookups use HTTP + text evidence.
- **Local vault:** identifiers stay in browser (localStorage/IndexedDB); letter fills client-side; clear/export controls; server never sees identifiers.

### 6.8 Privacy Choice Check (Stretch, factual indicators only)

- User-initiated only: user enters a domain and clicks "Check this site."
- Clean Playwright context; capture baseline: network requests, consent cookies (`usprivacy`, `OptanonConsent`, `CookieConsent`, etc.), consent-related localStorage/sessionStorage keys, known ad/tracker hosts, screenshot + HAR-lite.
- Action: click the site's own control ("Reject all", "Do Not Sell or Share", "Your Privacy Choices") or send `Sec-GPC: 1`.
- Capture after; compare and report factual signals:
  - consent cookie changed after opt-out?
  - opt-out payload flag observed (e.g. `optOut: true/false`) — field names/flags only, values redacted
  - known ad/tracker requests stopped or continued?
  - confirmation text shown ("opt-out request honored")?
- Save timestamped screenshot + HAR-lite; label "browser-observable indicator, not proof of backend conduct."
- **Never:** log in, submit personal data, capture PII, fuzz/scan/exploit, test non-public pages, bulk-test, or claim "wrongdoing/vulnerability/non-compliance."
- Cannot see backend storage/selling, hidden flags, or cookie syncing. The right-to-know request is the legal mechanism for backend data.

## 7. Data sources and provenance

- CPPA registry page: `https://cppa.ca.gov/data_broker_registry/`
- Current CSV: `https://cppa.ca.gov/data_broker_registry/registry.csv` — 625 rows, 78 columns, last updated 10/30/2026. The rendered page's table is JS-loaded; the CSV is authoritative.
- Prior: `registry2025.csv`, `registry2024.csv`, `complete-reg-data-brokers.csv` (2020–2023).
- DROP: `https://privacy.ca.gov/drop`
- Obligations: `https://privacy.ca.gov/data-brokers/`
- FAQ: `https://cppa.ca.gov/faq.html`
- Stretch only: Vermont, Texas, Oregon registries; DPA/DPO lists; state AG breach notices.

Registry observations from live CSV: 166 rights URLs point to homepage; 132 lack `http(s)` scheme; 139 have email domain mismatch; self-reported metrics include 58M delete requests and 98.8M opt-out requests; 46 brokers with ≥50 delete requests report >50% denial; 8 report median >45 days (7 of them with ≥50 delete requests). Treat self-reported data as self-reported.

## 8. Publishing-health scoring

**Live (0–100):** rights URL resolves 200 (30) · rights page has opt-out/consumer-rights language (25) · email present (15) · email domain matches site (10) · website resolves (10) · dedicated rights path, not homepage (10).

**Self-reported, separate:** fulfillment rate, denial rate, median days, volume — labeled "self-reported, not verified."

**Badges:** broken rights link, rights link is homepage, no opt-out language found, email domain mismatch, high self-reported denial, slow response. Factual wording only; no legal conclusions. Absence from registry ≠ non-compliance; high denial may be legitimate.

## 9. Architecture

```text
web/ (Next.js)
  /                 lookup
  /lookup/[id]      live agents + request cards + registry card + policy summary + evidence
  /registry         publishing index (filters, export)
  /registry/[id]    detail + evidence
  /tracker          countdowns, reply notes, escalation
  /methodology
api/ (FastAPI)
  orchestrator.py   asyncio + SSE
  crawlers/         home, policy, sitemap, wayback, pdf
  registry/         ingest, audit, match, score, drop
  agents/           PydanticAI + Fireworks: extract, policy_decode, draft, escalate
  evidence/         screenshot, har-lite, hashes
  deadlines/        CCPA/GDPR calculators
  fallback/         Jina/Firecrawl budgeted fallback
  consent_check/    deferred (stretch)
  db.py, models.py
supabase/migrations/
scripts/            ingest_registry.py, audit_registry.py
docs/               methodology.md, mockups.md
```

## 10. Tech stack and fallback budget

**Fetch order:**
1. `httpx` async HTTP/2 + `selectolax` — default, 80–90% of pages.
2. `curl_cffi` — 403/TLS/bot-blocked pages.
3. Jina Reader — hard pages; `X-Engine: direct` first, browser engine only if incomplete.
4. Firecrawl — JS-heavy pages where Jina fails; `formats: ["markdown"]` only.
5. Playwright — local precompute only: screenshots, HAR-lite, GPC tests, Choice Check, demo evidence.

**Registry bulk audit:** self-hosted only; no external credits.

**Free-tier facts:**
- Firecrawl Free: 1,000 credits/month, 2 concurrent, 10/min on `/scrape`; 1 credit/page; JSON adds +4; 403/404 still costs 1.
- Jina Reader: 20 RPM without key, 500 RPM with free key, 10M free tokens, 5-min URL cache; average browser-engine latency ~7.9s, direct engine faster.

**Hard caps (confirmed):**
- Jina: 100 req/day, 20k tokens/req, 8M/month, 2M reserved for demo.
- Firecrawl: 50 req/day, 900/month, 100 credits reserved for demo.
- Enforce with `fallback_usage(provider, day, month, requests, tokens_or_credits)`; check before, record after; cache by URL; fail closed to self-hosted result; label provider in evidence.
- Never call external for the 625-broker bulk audit.

**Other libraries:** `lxml` (sitemap), `PyMuPDF` (PDF), `tldextract`, `email-validator`, `hishel` or Postgres cache, `aiolimiter`, `tenacity`, `protego`, `orjson`, `asyncpg`, `pytest` + `respx`/`vcr`.

**LLM runtime:** PydanticAI + Fireworks OpenAI-compatible endpoint (`https://api.fireworks.ai/inference/v1`); `glm-5p3-flash` for extraction, `kimi-k3-fast` for drafting, `auto` fallback. No LangChain unless a specific need appears.

**Deployment:** Next.js on Vercel; FastAPI on Fly.io/Render; Supabase Postgres/Storage. Playwright runs locally for precomputed evidence.

## 11. Data model

- `companies` (id, domain, name, created_at)
- `lookups` (id, company_id, request_type, jurisdiction, status, started_at, finished_at)
- `evidence` (id, lookup_id, source_url, source_type, snippet, retrieved_at, content_hash, http_status)
- `evidence_artifacts` (id, lookup_id, kind [screenshot|har_lite], storage_path, sha256, created_at)
- `registry_brokers` (broker_id, year, name, dba, website, website_domain, email, phone, address, rights_url, rights_domain, categories jsonb, sold_to jsonb, regulations jsonb, source_url, retrieved_at)
- `registry_metrics` (broker_id, year, delete/know/opt-out/limit totals, whole/part/denied, mean/median days, fulfillment_rate, denial_rate)
- `registry_link_checks` (id, broker_id, kind, url, http_status, final_url, redirected, content_type, language_found, is_homepage, snippet, content_hash, checked_at, error)
- `registry_matches` (lookup_id, broker_id, match_type, confidence)
- `policy_summaries` (id, lookup_id, summary jsonb, created_at)
- `letters` (id, lookup_id, jurisdiction, request_type, body_md, placeholders jsonb, created_at)
- `requests` (id, lookup_id, sent_at, ack_due_at, response_due_at, optout_due_at, status, notes)
- `replies` (id, request_id, received_at, outcome, notes)
- `escalations` (id, request_id, kind, body_md, created_at)
- `consent_checks` (id, lookup_id, url, action, baseline jsonb, after jsonb, signals jsonb, artifacts jsonb, checked_at) — stretch
- `fallback_usage` (provider, day, month, requests, tokens_or_credits)
- `events` (id, lookup_id, agent, status, message, ts)

## 12. API endpoints

- `POST /api/lookup` → `{lookup_id}`
- `GET /api/lookup/{id}/stream` (SSE)
- `GET /api/lookup/{id}` → full result
- `POST /api/requests/{id}/sent` → start clocks
- `POST /api/requests/{id}/reply` → log reply notes
- `GET /api/lookup/{id}/export.pdf`
- `GET /api/registry` → paginated/filterable index
- `GET /api/registry/{broker_id}` → detail + evidence
- `GET /api/registry/export.csv`
- `POST /api/registry/audit` → admin trigger or CLI only
- `POST /api/consent-check` → stretch; user-initiated

## 13. Build order (mockup-first)

- **Dec 15:** register; Ultra-fast challenge; `nexus login` + agent; scaffold Next.js + shadcn/ui; static mock-data screens (landing, result, registry, tracker); schema; registry ingest (current + prior); index skeleton; CSV parser unit test. **~7 h**
- **Dec 16:** wire registry audit + index + match; one domain end-to-end; score/audit tests. **Gate:** one domain + registry index working. **~8 h**
- **Dec 17:** lookup orchestrator + crawlers + LLM extraction + verify + failure/conflict + SSE; quote-validation tests. **Freeze scope. ~8 h**
- **Dec 18:** letters (CCPA/GDPR), all clocks, tracker, escalation, DROP, reply notes; deadline-clock tests; submission draft. **~8 h**
- **Dec 19:** deploy; 8–10 domain smoke tests + 20-broker audit spot check + UI walkthrough; fix. Optional modules only if green. **~8 h**
- **Dec 20:** video, README, methodology, Nexus proof, submission; buffer. **~6 h**
- **Deadline:** Sun Dec 20, 8:59 PM Pacific / 11:59 PM Eastern / Mon Dec 21, 04:59 UTC.

**Gates:**
- **Dec 16 EOD:** one domain + registry index working, else cut optional items.
- **Dec 17 EOD:** freeze features; no new features after.
- **Dec 19 EOD:** tests pass; if not, stop coding, fix only blockers, record video.
- **Submit by Sun Dec 20, 8:59 PM Pacific / 11:59 PM Eastern (Mon Dec 21, 04:59 UTC):** submission complete; no code changes after.

**Cut order:** proof capture → policy decoder → local vault → reply notes → escalation. Never cut Must. DROP stays (1 h).

## 14. Testing plan

- **Unit:** CSV parser, publishing-health score, all deadline clocks, quote validation, fallback budget.
- **Integration:** mocked HTTP (`respx`/`vcr`); one real domain per route type.
- **Smoke:** 8–10 domains — buried route, no-route, registry broker, small company, PDF policy, JS page.
- **Registry:** 20-broker spot check; verify counts and link statuses.
- **UI:** lookup → result → letter → tracker → export PDF → registry filters → mobile.
- **Submission dry run:** public repo, video, Nexus proof, live links.

## 15. Official judging demo (~4 minutes, human voice)

Recorded in the buildathon website **Demo** tab (enter project name first; 5-minute cap; one take; **own human voice required — AI narration is disqualified**). Full script in `docs/demo-video-script.md`.

1. **0:00–0:25 — Problem:** homepage; who it's for and the task they struggle with.
2. **0:25–0:55 — Walkthrough + Nexus task:** what was built; one real task done with Nexus in OpenCode (registry audit worker: 625 brokers / 1,250 URLs in ~84s); state the actual Nexus model option used; show the resulting feature/code.
3. **0:55–2:35 — Live walmart.com lookup:** streaming agents → verified email route + source quote + request draft → opt-out toggle → mark sent → tracker deadlines.
4. **2:35–3:25 — Registry + honest failure:** `/registry` stats/filter → broker detail evidence → `example.com` shows “Could not verify” with official privacy page only.
5. **3:25–4:00 — Favorite Nexus feature:** say “My favorite feature about Fireworks Nexus is…” with a concrete build example; close on app/repo.

## 16. Submission checklist

- Public GitHub repo.
- Project overview: user, problem, approach.
- Demo video: recorded in the website Demo tab; ~4 minutes, 5-minute cap, human voice only (AI narration disqualified); problem, walkthrough + real Nexus build task, live run, favorite Nexus feature.
- Builder/track info: Indie, solo, OpenCode, Nexus model option (resolve open-only vs open+closed before submitting).
- Private Nexus proof: Account ID + specific build-task note + two screenshots (Analytics → Usage: build-week dates, total tokens, model names; Savings: last seven days, savings, spend); redact email/API keys/billing.
- Social profiles (LinkedIn/X/Discord) or mark none.
- Review → “I’m ready to submit” → Submit.
- Disclose prior docx exploration, starter-kit mention, and material AI assistance.
- Keep links live through judging.

## 17. Risks and mitigations

- 625-site audit blocked/slow → concurrency, timeouts, cache, fallback top 200.
- Playwright bot detection → optional only; fall back to text evidence; precompute demo evidence.
- LLM hallucination → verbatim quote validation; deterministic fallback.
- Scope creep → freeze Dec 17; cut optional/stretch first, never Must.
- Legal/defamation → factual framing, methodology, timestamps, disclaimers; no legal verdicts.
- Free-tier exhaustion → hard caps, reserve, cache, fail closed.
- Supabase latency → `asyncpg`, simple queries, local Postgres fallback.
- Time → solo; Must is the demo; optional modules only after Must + committed Should are green.

## 18. Definition of done

- 625 ingested; audit completes with <5% hard errors; index filters/export work.
- 8/10 lookup domains return a verified route or honest "not found"; zero fabricated contacts.
- Registry match + DROP flag correct.
- CA/EU letters and all clocks tested.
- Tracker + escalation + reply notes work.
- Deployed; video + submission + Nexus proof complete.
- Optional modules only if built and tested.

## 19. Guardrails

- No server-side request-draft identifiers; tracker records are session-scoped anonymous metadata; no auto-submit; no bulk deletion; no automated breach matching; no compliance verdicts; no server-side selling inferences; no scraping others' personal data; no vulnerability scanning/exploitation; no wrongdoing claims.
- Respect robots.txt, terms, rate limits; identified user-agent; cache; public pages only.
- Label self-reported data; provide methodology, timestamps, correction path.
- "General information, not legal advice."

## 20. Assumptions

- Working title: **Privacy Rights Autopilot**.
- Indie track, solo.
- California-first; GDPR template support.
- Fallback caps as proposed.
- Demo domains validated before recording (Adobe, Walmart, NYT, Zebra, one registry broker, one no-route small company).
- No server-side request-draft PII; tracker notes only; local vault optional.
- Privacy Choice Check stays Stretch, factual indicators only.

## 21. Deadline verdict

**Feasible with the deadline-safe scope, if the gates are enforced.** Estimate: ~45–54 h total vs ~44–55 h available. Mockup-first reduces UI risk; precomputed registry audit and demo evidence reduce demo risk. Optional modules are not part of the commitment. If Dec 16 or Dec 17 gates slip, cut optional items immediately and protect testing + video + submission time.

---

## Appendix A — ASCII wireframes

### A.1 Landing / lookup

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ Privacy Rights Autopilot      Lookup   Registry   Tracker   Methodology    │
├─────────────────────────────────────────────────────────────────────────────┤
│ Know your privacy rights. Find the real route.                             │
│ Evidence-backed requests for any company — with deadlines and proof.       │
│                                                                             │
│ [CCPA/CPRA] [GDPR templates] [Evidence-backed] [No auto-submit]            │
│                                                                             │
│ Company domain  [ acme.com                                      ]           │
│ Requests        [x] Right to know  [x] Opt out  [ ] Delete  [ ] Correct    │
│ Jurisdiction    [ California (CCPA/CPRA) ▾ ]                               │
│                          [ Find my privacy route → ]                       │
│ We never ask for your personal information. You fill details locally.      │
│                                                                             │
│ 1 Find route  →  2 Draft request  →  3 Track deadline                      │
│                                                                             │
│ California Data Broker Publishing Index                                    │
│ [625 brokers] [166 homepage-only] [46 high denial] [8 slow]                │
│ [ Explore the index → ]                                                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

### A.2 Live lookup + result

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ acme.com · California · checked Dec 15, 2026        [ Re-run ] [ Export ]  │
├─────────────────────────────────────────────────────────────────────────────┤
│ AGENTS                                                                      │
│ [Home ✓ 210ms] [Policy ✓ 480ms] [Sitemap ✓ 90ms] [Wayback ✓ 320ms]          │
│ [Registry ✓ 12ms] [Extract ✓ 840ms] [Verify ✓ 180ms] [Letter ✓ 620ms]       │
├─────────────────────────────────────────────────────────────────────────────┤
│ RIGHT TO KNOW — Verified · Email · High confidence                         │
│ privacy@acme.com                                          [ Copy ] [ Open ] │
│ "You may submit a request to know by emailing privacy@acme.com."            │
│ Source: acme.com/privacy-policy · checked Dec 15, 2026                      │
│ [ Draft letter ]  [ View evidence ]                                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ OPT OUT OF SALE/SHARE — Verified · Toggle · High confidence                │
│ "Your Privacy Choices"  https://acme.com/your-privacy-choices               │
│ Source: acme.com/footer · checked Dec 15, 2026      [ Open ] [ Show steps ] │
├─────────────────────────────────────────────────────────────────────────────┤
│ REGISTRY · Registered California data broker: Yes                          │
│ Acme Data LLC · Publishing health 70/100 · DROP covered                     │
│ Self-reported: 82% fulfilled · 12% denied · median 4 days · 1,200 requests  │
│ [ View broker detail → ]                                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│ POLICY SUMMARY (quote-backed)                                               │
│ Collected: identifiers, geolocation, browsing history                      │
│ Sold/shared: advertising partners, analytics                                │
│ Retention: "as long as necessary" (ambiguous)                               │
├─────────────────────────────────────────────────────────────────────────────┤
│ EVIDENCE   [ Sources ] [ Screenshot ] [ HAR-lite ] [ Registry ]             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### A.3 Registry publishing index

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ California Data Broker Publishing Index                  [ Export CSV ]     │
│ [625 brokers] [166 homepage-only] [132 no scheme] [46 high denial]          │
├─────────────────────────────────────────────────────────────────────────────┤
│ Search [        ]  Category [All ▾]  Sold to [All ▾]  Status [All ▾]        │
│ [x] Broken link  [x] Homepage-only  [ ] High denial  [ ] Slow  [ ] DROP     │
├─────────────────────────────────────────────────────────────────────────────┤
│ Broker            Rights URL            Health   Fulfilled  Denied  Median  │
│ Acme Data LLC     acme.com/privacy      70/100   82%        12%     4d      │
│ Beta Metrics Inc  beta.com (homepage)   35/100   60%        35%     18d     │
│ Gamma Holdings    gamma.com/404         10/100   41%        55%     52d     │
└─────────────────────────────────────────────────────────────────────────────┘
```

### A.4 Tracker

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ My Requests                                                                 │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ acme.com · Right to know · Sent Dec 15                                  │ │
│ │ [ Ack due in 8 business days ] [ Response due in 44 days ]              │ │
│ │ Reply notes: [ waiting for response... ]              [ Escalate ]      │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ beta.com · Opt out · Sent Dec 1                                         │ │
│ │ [ OVERDUE by 3 business days ]                                          │ │
│ │ [ Generate follow-up + CPPA complaint ]                                 │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### A.5 Terminal view — SSE stream

```text
$ curl -N http://localhost:8000/api/lookup/abc123/stream
event: agent
data: {"agent":"home_crawl","status":"done","ms":210,"links":14}
event: agent
data: {"agent":"registry_match","status":"done","ms":12,"matched":true}
event: agent
data: {"agent":"extract","status":"done","ms":840,"candidates":2}
event: result
data: {"request":"know","status":"verified","route":"email","value":"privacy@acme.com","confidence":"high"}
event: done
data: {"lookup_id":"abc123","elapsed_ms":4200}
```

## Appendix B — UI ↔ backend flow

### B.1 Lookup flow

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

### B.2 Registry batch flow

```text
CPPA CSV (current + prior)
  → ingest.py → registry_brokers + registry_metrics
  → audit.py (httpx async, 20 concurrency) → registry_link_checks
  → score.py → publishing health
  → /registry + per-company match
```

### B.3 Tracker flow

```text
Mark sent → deadlines/ccpa.py | gdpr.py → requests rows
  → /tracker countdowns
  → if overdue → escalation template → copy/download
```
