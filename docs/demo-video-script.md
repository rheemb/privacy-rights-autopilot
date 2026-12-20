# Demo Video Script — Privacy Rights Autopilot

**Target length:** 90 seconds (hard max 2 minutes)  
**Track:** Indie · **Builder:** solo · **Coding agent:** OpenCode connected to Fireworks Nexus Auto  
**Repo:** https://github.com/rheemb/privacy-rights-autopilot

> The official video guide asks for four things: the problem, your walkthrough (what you built + how you used Nexus), a working demo with a real input, and “My favorite feature about Fireworks Nexus is…”. This script covers all four in order.

---

## Pre-recording checklist

1. Start both local servers (PowerShell):
   ```powershell
   cd D:\bUILD\api
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
   ```powershell
   cd D:\bUILD\web
   npm run start -- -p 3000
   ```
2. Confirm `http://127.0.0.1:8000/api/health` returns `{"status":"ok"}` and `http://localhost:3000` loads.
3. Open a clean browser window (no bookmarks bar, 110–125% zoom, notifications off).
4. **Never show `api/.env` or your API key on screen.**
5. Confirm `/tracker` shows the demo rows. If not, seed an overdue opt-out row:
   ```powershell
   $body = @{ company = 'beta-metrics.example'; request_type = 'optout'; jurisdiction = 'CA'; sent_at = '2026-12-01T12:00:00Z' } | ConvertTo-Json
   Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/requests' -ContentType 'application/json' -Body $body
   ```
6. Confirm your exact Nexus model option (open-weights-only or open + closed) for the submission form. The voiceover just says “Fireworks Nexus Auto”.
7. Optional: clear old `walmart.com` lookups if you want the lookup to look fresh:
   ```powershell
   cd D:\bUILD\api
   .\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('privacy_route.db'); c.execute('delete from lookups where domain=?', ('walmart.com',)); c.commit()"
   ```

---

## 90-second script

### 0:00–0:10 — The problem (10s)

**Visual:** Landing page at `http://localhost:3000` → use `http://localhost:3000`. Slowly scroll from the hero to the lookup form. Text overlay: `The problem`.

**Voiceover:**
> Consumers have privacy rights, but the contact is buried, policies are vague, and deadlines go untracked. I'm building Privacy Rights Autopilot for the Indie track.

### 0:10–0:22 — What I built + Nexus (12s)

**Visual:** Quick cut to your OpenCode / Fireworks Nexus Auto session (or Nexus dashboard) for 3–4 seconds, then back to the landing page. Text overlay: `Built with OpenCode + Fireworks Nexus Auto`.

**Voiceover:**
> It finds the real privacy route for any company, drafts the request, tracks the legal clock, and proves what happened. I built it with OpenCode connected to Fireworks Nexus Auto, using Next.js, FastAPI, and SQLite.

### 0:22–0:50 — Live lookup demo (28s)

**Visual:**
1. On the landing page, type `walmart.com` in **Company domain** (or click the `walmart.com` example chip). Keep **Right to know** and **Opt out of sale/share** checked, jurisdiction **California (CCPA/CPRA)**. Click **Find my privacy route**.
2. On `/lookup/walmart.com`, let the **Agents** cards stream in live: Home crawl, Policy crawl, Sitemap, Wayback, Registry match, Extract, LLM extract, Conflict check, Verify, Letter.
3. Point at the **Right to know** card: `Verified · Email`, `globalprivacy@wal-mart.com`, medium confidence, and the verbatim quote + source URL + checked date.
4. Click **Copy-ready request letter** to show the letter preview (optional: open **Fill details locally** briefly, but do not type real personal info).
5. Point at the **Opt out of sale/share** card: `Verified · Toggle / link`, “Your Privacy Choices”, `https://www.walmart.com/privacyrequest`, and the steps.
6. Scroll to **Registry check** (“Not found in the 2026 CPPA registry” with the absence ≠ non-compliance note) and the **DROP handoff** card.
7. Click **Mark as sent** on the Right to know card; wait for the “Added to tracker” toast.

**Voiceover:**
> Here's a live lookup for walmart.com in California. Agents stream in as they crawl the footer, policy pages, and sitemap. For right-to-know, it found globalprivacy@wal-mart.com with the exact quote and checked date. For opt-out, it found the “Your Privacy Choices” link. Every route is verified, or it honestly says it couldn't verify. This is the DROP handoff: California's DROP system handles deletion for registered brokers, and we cover the gaps.

### 0:50–1:05 — Tracker + escalation (15s)

**Visual:**
1. Click **View tracker →** from the toast (or open `/tracker`).
2. Point at the new `walmart.com · Right to know` card and its countdown chips: **Ack due**, **Response due**, **Max response if extended**.
3. Scroll to the overdue `beta-metrics.example · Opt out of sale/share` card, click **Escalate**, and show the follow-up + CPPA/AG complaint draft.
4. Optional: type a short note in **Reply notes** and click **Save notes**.

**Voiceover:**
> Once I submit through the official channel, I mark it as sent. The tracker starts the CCPA clocks: ten business days to acknowledge, forty-five days to respond, and up to ninety if extended. If a deadline passes, it drafts a follow-up and a complaint to the California Privacy Protection Agency and Attorney General.

### 1:05–1:20 — California Data Broker Publishing Index (15s)

**Visual:**
1. Open `/registry`.
2. Show the stat cards: **625 Registered brokers**, **166 Rights link is homepage**, **46 High self-reported denial**, **8 Slow self-reported response**, and “Showing 625 of 625 brokers · 625 live-checked”.
3. Choose **High self-reported denial** in the status filter (or **Broken rights link**) to show the table update.
4. Open a broker detail page, e.g. `http://localhost:3000/registry/1000` (01Advertising Inc.) to show **Publishing health 100/100**, self-reported metrics, and live-check evidence.

**Voiceover:**
> The second half is the California Data Broker Publishing Index: all 625 brokers from the official CPPA registry, live-checked. We found 166 rights links that just point to the homepage and 223 non-200 responses. Each broker gets a transparent publishing-health score and self-reported response metrics.

### 1:20–1:30 — Favorite Nexus feature + close (10s)

**Visual:** Back to the landing page or a clean end card showing the repo URL. Text overlay: `github.com/rheemb/privacy-rights-autopilot`.

**Voiceover:**
> My favorite feature about Fireworks Nexus is Nexus Auto: it routes each turn to the right model, and ultra-fast open-weight models handle extraction in seconds. For this build, the runtime extraction step calls Nexus auto with strict quote validation. Everything is open-source at github.com/rheemb/privacy-rights-autopilot.

---

## Optional extra shots (only if your video is under 2 minutes)

- **PDF report:** On `/lookup/walmart.com`, click **Export PDF** to show the generated report (`/api/lookup/{id}/export.pdf`).
- **Honest failure:** Run `example.com` → both requests show **Could not verify** with the official privacy page, no draft.
- **Conflict state:** Mention that if a company says “we do not sell” while the CPPA filing reports sold/shared recipients, the card shows **Sources disagree** and no draft.
- **Local vault:** Under a verified letter, click **Fill details locally** to show the browser-only identifier form.

---

## Recording tips

- Record at 1080p, 30fps; browser zoom 110–125% so text is readable.
- Use a cursor highlight or slow pointer movement; pause ~1s on each key result card.
- Record voiceover separately if possible; keep pace around 150–160 words per minute.
- Do not show `api/.env`, terminal API keys, real personal information, or the local vault with real data.
- End with the repo URL visible on screen for at least 2 seconds.
- Say the required line exactly: **“My favorite feature about Fireworks Nexus is…”**
