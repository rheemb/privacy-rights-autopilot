# Submission Timeline — Sun Dec 20, 2026

**Now:** 4:00 PM EST / 1:00 PM PST  
**Target submit:** 10:59 PM EST / 7:59 PM PST (1 hour before deadline)  
**Hard deadline:** 11:59 PM EST / 8:59 PM PST / Mon Dec 21, 04:59 UTC  
**Repo:** https://github.com/rheemb/privacy-rights-autopilot (clean, commit `d02aa4f`)  
**Servers:** API `:8000` ok, web `:3000` 200

> Submit **as soon as every dashboard item is green** — don’t wait for 10:59 PM. The 10:59 PM checkpoint is the latest allowed; 11:59 PM EST is the hard cutoff.

---

## Time-blocked plan (EST / PST)

### 4:00–4:15 PM EST / 1:00–1:15 PM PST — Unblock + triage (do this first)

- [ ] Open the submission dashboard **Review** tab and note every disabled/incomplete item.
- [ ] **Resolve the Nexus model category now:** check the OpenCode sessions used for this project.
  - If all project work used open models → keep **Nexus Auto (open only)**.
  - If any closed models were used for project work → update to **Open + closed** if the portal allows, or ask in **#nexus** immediately. Don’t wait until the end.
- [ ] Confirm project name: `Privacy Rights Autopilot`.
- [ ] Confirm servers: `http://127.0.0.1:8000/api/health` → `{"status":"ok"}`, `http://localhost:3000` → 200.
- [ ] Keep the 4-minute script open: `docs/demo-video-script.md`.

### 4:15–4:35 PM EST / 1:15–1:35 PM PST — Project details + profiles

- [ ] Project name: `Privacy Rights Autopilot`
- [ ] GitHub link: `https://github.com/rheemb/privacy-rights-autopilot`
- [ ] Description:
  > Privacy Rights Autopilot helps consumers find verified privacy request channels, draft requests, and track response deadlines.
- [ ] Disclosures:
  > Prior work: an exploration document discussed the privacy-rights concept; the starter kit mentioned there was not present and the project was rebuilt from scratch during the build week. Material AI assistance: OpenAI Codex/ChatGPT and OpenCode were used for planning, coding, testing, and documentation; Fireworks Nexus Auto was used for runtime structured extraction. The submitted code was built during the buildathon.
- [ ] Social profiles: add LinkedIn, X, and Discord — or mark the accounts you don’t have.

### 4:35–4:55 PM EST / 1:35–1:55 PM PST — Private Nexus proof

- [ ] Screenshot 1: **Analytics → Usage** — build-week dates, total tokens, model names.
- [ ] Screenshot 2: **Savings** — last seven days, savings, and spend.
- [ ] Keep **Nexus Account ID visible**; redact email addresses, API keys, and billing details.
- [ ] Enter Nexus Account ID.
- [ ] Note about the specific build task (adapt as needed):
  > I used Nexus in OpenCode to build the Privacy Rights Autopilot registry audit worker and publishing index — an async Python pipeline that live-checks 625 California data brokers (1,250 URLs) and scores publishing health. I also built the SSE streaming lookup pipeline with deterministic extraction plus Fireworks Nexus Auto structured extraction with verbatim quote validation.
- [ ] Upload both screenshots.

### 4:55–5:10 PM EST / 1:55–2:10 PM PST — Demo prep

- [ ] Open tabs: `http://localhost:3000`, `/registry`, `/registry/1000`, `/tracker`.
- [ ] Confirm `/tracker` shows the demo rows. If not, seed the overdue row:
  ```powershell
  $body = @{ company = 'beta-metrics.example'; request_type = 'optout'; jurisdiction = 'CA'; sent_at = '2026-12-01T12:00:00Z' } | ConvertTo-Json
  Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/requests' -ContentType 'application/json' -Body $body
  ```
- [ ] Optional fresh demo: delete the old walmart lookup:
  ```powershell
  cd D:\bUILD\api
  .\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('privacy_route.db'); c.execute('delete from lookups where domain=?', ('walmart.com',)); c.commit()"
  ```
- [ ] In the website **Demo** tab: enter project name `Privacy Rights Autopilot`; test mic and screen share.
- [ ] Close notifications/extra tabs; browser zoom 110–125%; **never show `api/.env` or API key**.
- [ ] Rehearse the exact model-option sentence you will say (open-only or open+closed — must match what you actually used).

### 5:10–6:00 PM EST / 2:10–3:00 PM PST — Record judging demo

- [ ] Record in the website **Demo** tab. **Own human voice only** — AI narration is disqualified; native language is allowed.
- [ ] Aim ~4:00; recorder stops at 5:00. One take is selected for judging.
- [ ] Follow the timing in `docs/demo-video-script.md`:
  - 0:00–0:25 — homepage + problem
  - 0:25–0:55 — workflow + one real Nexus build task + actual model option + show feature/code
  - 0:55–2:35 — walmart.com live → verified route + quote + draft → Mark as sent → tracker deadline
  - 2:35–3:25 — `/registry` + broker detail evidence → `example.com` honest failure
  - 3:25–4:00 — “My favorite feature about Fireworks Nexus is…” + repo URL
- [ ] Watch the take; re-record once if something is missing. Select the best take.

### 6:00–6:20 PM EST / 3:00–3:20 PM PST — Dashboard verification

- [ ] All sections show complete (project details, demo, Nexus proof, profiles, model category).
- [ ] If the Nexus model-category answer is still pending, follow up in `#nexus`.
- [ ] Do not submit while any item is red or inconsistent.

### 6:20–6:45 PM EST / 3:20–3:45 PM PST — Review + submit if green

- [ ] Open **Review**, check everything once more.
- [ ] Select **I’m ready to submit** → click **Submit**.
- [ ] Screenshot the confirmation page.

### 6:45–10:15 PM EST / 3:45–7:15 PM PST — Buffer / waiting window

- [ ] If waiting on `#nexus`, keep checking; use the time to optionally post a short `#show-your-build` clip (community only, not judging; safe to skip).
- [ ] Optional hosted deploy is **not required** — do not risk the submission for it.
- [ ] Re-check the dashboard periodically.

### 10:15–10:45 PM EST / 7:15–7:45 PM PST — Final confirmation window

- [ ] Confirm dashboard shows **submitted** (not draft).
- [ ] Confirm repo is public: `https://github.com/rheemb/privacy-rights-autopilot`.
- [ ] Confirm selected video take is saved.
- [ ] Keep confirmation screenshot.

### 10:59 PM EST / 7:59 PM PST — Latest target submit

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
