# Submission Timeline — Sun Dec 20, 2026 (from 5:00 PM EST)

**Now:** 5:00 PM EST / 2:00 PM PST  
**Target submit:** 10:59 PM EST / 7:59 PM PST (1 hour before deadline)  
**Hard deadline:** 11:59 PM EST / 8:59 PM PST / Mon Dec 21, 04:59 UTC  
**Submission dashboard:** https://ultra-fast-buildathon.fireworks.ai/dashboard/submit  
**Application/model category:** https://ultra-fast-buildathon.fireworks.ai/dashboard?view=application  
**Repo:** https://github.com/rheemb/privacy-rights-autopilot (commit `30f06fe` or newer)  
**Live app:** https://rights-autopilot.vercel.app/ — Vercel frontend + Render API + Supabase Postgres, 625 audited brokers, session-scoped tracker

> **Rule:** required submission items come first. The live deployment is already up — skip the hosting blocks below if complete. Submit as soon as everything is green — don’t wait for 10:59 PM.

---

## Time-blocked plan (EST / PST)

### 5:00–5:10 PM EST / 2:00–2:10 PM PST — Triage + accounts (do first)

- [ ] Open the submission dashboard `/dashboard/submit` and application `/dashboard?view=application`; note every incomplete item.
- [ ] **Resolve the Nexus model category now:** check the OpenCode sessions used for this project.
  - All project work used open models → keep **Nexus Auto (open only)**.
  - Any closed models used for project work → update to **Open + closed** if the portal allows, or ask in **#nexus** immediately.
- [ ] Confirm live site: `https://rights-autopilot.vercel.app/api/health` → `{"status":"ok"}`; open the homepage to warm up Render (first request can take 30–60s).
- [ ] Keep `docs/demo-video-script.md` open.

### 5:10–5:35 PM EST / 2:10–2:35 PM PST — Hosting part 1: Supabase + Render (already live — skip if complete)

- [ ] **Supabase:** New project → wait for provisioning → SQL Editor → paste `supabase/migrations/0001_init.sql` → Run.
- [ ] Copy the **Session pooler** connection URI; change `postgresql://` to `postgresql+asyncpg://`. URL-encode special characters in the password.
- [ ] **Render:** New → Blueprint → select `rheemb/privacy-rights-autopilot` (reads `render.yaml`).
- [ ] Set env vars: `DATABASE_URL` = Supabase URI; `FIREWORKS_API_KEY` = your key; `CORS_ORIGINS` = placeholder or your Vercel URL later.
- [ ] Deploy on Free. Wait for build; test `https://<render-service>.onrender.com/api/health` → `{"status":"ok"}`.

### 5:35–5:50 PM EST / 2:35–2:50 PM PST — Hosting part 2: Vercel + seed + verify (already live — skip if complete)

- [ ] **Vercel:** Add New → Project → import `rheemb/privacy-rights-autopilot`.
- [ ] **Root Directory = `web`** (important); framework Next.js; env `API_URL = https://<render-service>.onrender.com`; Deploy.
- [ ] Seed hosted DB from your PC (PowerShell):
  ```powershell
  cd D:\bUILD\api
  $env:DATABASE_URL = "postgresql+asyncpg://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres"
  .\.venv\Scripts\python.exe scripts\ingest_registry.py
  .\.venv\Scripts\python.exe scripts\audit_registry.py --concurrency 20
  ```
- [ ] Verify: `https://<vercel-app>/api/health` → ok; `https://<vercel-app>/api/registry/summary` → `audited_brokers: 625`; open the live site and run a lookup.
- [ ] Optional: update Render `CORS_ORIGINS` to your Vercel URL and redeploy the API.
- [ ] **HARD CUTOFF 5:50 PM EST:** if hosting is blocked or not live, stop and move to required submission items. You can return to it during the 8:00–10:15 PM buffer, or skip it — live hosting is optional.

### 5:50–6:10 PM EST / 2:50–3:10 PM PST — Project details + disclosures + profiles

- [ ] Project name: `Privacy Rights Autopilot`
- [ ] GitHub link: `https://github.com/rheemb/privacy-rights-autopilot`
- [ ] Description:
  > Privacy Rights Autopilot helps consumers find verified privacy request channels, draft requests, and track response deadlines.
- [ ] Disclosures:
  > Prior work: an exploration document discussed the privacy-rights concept; the starter kit mentioned there was not present and the project was rebuilt from scratch during the build week. Material AI assistance: OpenAI Codex/ChatGPT and OpenCode were used for planning, coding, testing, and documentation; Fireworks Nexus Auto was used for runtime structured extraction. The submitted code was built during the buildathon.
- [ ] Social profiles: add LinkedIn, X, and Discord — or mark the accounts you don’t have.
- [ ] If model-category answer arrived, update application now; if not, follow up in `#nexus`.

### 6:10–6:30 PM EST / 3:10–3:30 PM PST — Private Nexus proof

- [ ] Screenshot 1: **Analytics → Usage** — build-week dates, total tokens, model names.
- [ ] Screenshot 2: **Savings** — last seven days, savings, and spend.
- [ ] Keep **Nexus Account ID visible**; redact email addresses, API keys, and billing details.
- [ ] Enter Nexus Account ID + specific build-task note:
  > I used Nexus in OpenCode to build the registry audit worker and publishing index: an async Python pipeline that live-checks all 625 California data brokers (1,250 URLs) and scores publishing health. I also built the SSE streaming lookup pipeline with deterministic extraction plus Fireworks Nexus Auto structured extraction with verbatim quote validation.
- [ ] Upload both screenshots.

### 6:30–6:45 PM EST / 3:30–3:45 PM PST — Demo prep

- [ ] Open tabs: `https://rights-autopilot.vercel.app/`, `/registry`, `/registry/1000`, `/tracker` (local `http://localhost:3000` only as fallback).
- [ ] `/tracker` starts empty — tracker records are isolated per browser session. During the recording, click **Mark as sent** on the walmart right-to-know card and show the new request with its deadline clocks.
- [ ] Optional fresh demo: delete the old walmart lookup:
  ```powershell
  cd D:\bUILD\api
  .\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('privacy_route.db'); c.execute('delete from lookups where domain=?', ('walmart.com',)); c.commit()"
  ```
- [ ] In website **Demo** tab: enter project name `Privacy Rights Autopilot`; test mic and screen share.
- [ ] Close notifications/extra tabs; browser zoom 110–125%; **never show `api/.env` or API key**.
- [ ] Rehearse the exact model-option sentence (open-only or open+closed — must match what you actually used).

### 6:45–7:35 PM EST / 3:45–4:35 PM PST — Record judging demo

- [ ] Record in the website **Demo** tab. **Own human voice only** — AI narration is disqualified; native language is allowed.
- [ ] Aim ~4:00; recorder stops at 5:00; one take is selected for judging.
- [ ] Follow timing in `docs/demo-video-script.md`:
  - 0:00–0:25 — homepage + problem
  - 0:25–0:55 — workflow + one real Nexus build task + actual model option + show feature/code
  - 0:55–2:35 — `walmart.com` live → verified route + quote + draft → Mark as sent → tracker deadlines
  - 2:35–3:25 — `/registry` + broker detail evidence → `example.com` honest failure
  - 3:25–4:00 — “My favorite feature about Fireworks Nexus is…” + repo URL
- [ ] Watch the take; re-record once if something is missing; select the best take.

### 7:35–7:55 PM EST / 4:35–4:55 PM PST — Dashboard verification + submit if green

- [ ] All sections complete: project details, demo, Nexus proof, profiles, model category.
- [ ] If model-category answer still pending, follow up in `#nexus`; do not submit while inconsistent.
- [ ] Open **Review** → select **I’m ready to submit** → click **Submit**.
- [ ] Screenshot the confirmation page.

### 7:55–10:15 PM EST / 4:55–7:15 PM PST — Buffer / waiting window

- [ ] If waiting on `#nexus`, keep checking; escalate there if needed.
- [ ] If hosting was cut off at 5:50 PM and you want it live, finish it now (optional; don’t risk the submission).
- [ ] Optional Discord `#show-your-build` clip (community only, not judging; safe to skip).
- [ ] Re-check dashboard periodically; if already submitted, confirm status stays **submitted**.

### 10:15–10:45 PM EST / 7:15–7:45 PM PST — Final confirmation window

- [ ] Confirm dashboard shows **submitted** (not draft).
- [ ] Confirm repo is public: `https://github.com/rheemb/privacy-rights-autopilot`.
- [ ] Confirm selected video take is saved.
- [ ] Keep confirmation screenshot.

### 10:59 PM EST / 7:59 PM PST — Latest target submit (1 hour before deadline)

### 11:59 PM EST / 8:59 PM PST / Mon Dec 21, 04:59 UTC — HARD DEADLINE

---

## Quick copy-paste texts

**Description**
> Privacy Rights Autopilot helps consumers find verified privacy request channels, draft requests, and track response deadlines.

**Specific Nexus build-task note**
> I used Nexus in OpenCode to build the registry audit worker and publishing index: an async Python pipeline that live-checks all 625 California data brokers (1,250 URLs) and scores publishing health. I also built the SSE streaming lookup pipeline with deterministic extraction plus Fireworks Nexus Auto structured extraction with verbatim quote validation.

**Favorite Nexus feature (say exactly this opening)**
> My favorite feature about Fireworks Nexus is Nexus Auto. It routes each turn to the right model, and the ultra-fast open-weight models made it fast to build and test. For example, I used it in OpenCode to build the 625-broker audit worker and the streaming lookup pipeline.

## Do not forget

- [ ] Human voice only; no AI narration.
- [ ] Never show `.env` or API key on screen.
- [ ] Model option in the video must match the application.
- [ ] Submit early if green — don’t wait for 10:59 PM.
