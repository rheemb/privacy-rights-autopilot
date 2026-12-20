# Official Judging Demo Script — Privacy Rights Autopilot

**Target:** ~4 minutes (recorder stops at 5 minutes)  
**Where to record:** the buildathon website **Demo** tab (enter project name `Privacy Rights Autopilot` first)  
**Voice:** your own human voice — **AI-generated narration is disqualified**; you may speak in your native language  
**Submission:** one take is selected for judging  
**Live app:** https://rights-autopilot.vercel.app/ (use the live site for recording; localhost is only a fallback if Render cold-starts)  
**Repo:** https://github.com/rheemb/privacy-rights-autopilot

> Read the talking points naturally in your own words. The sample narration below is a guide, not a word-for-word script. Do not read in a robotic/AI voice.

---

## Before you press record

1. **Warm up the live site:** open `https://rights-autopilot.vercel.app/` and `https://rights-autopilot.vercel.app/api/health` → `{"status":"ok"}`. Render free may take 30–60s on the first request, so open the lookup page once before recording.
   - **Fallback only if live is unavailable:** start local servers (`cd D:\bUILD\api; .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000` and `cd D:\bUILD\web; npm run start -- -p 3000`) and use `http://localhost:3000`.
2. Enter the project name `Privacy Rights Autopilot` in the website’s Demo tab before recording.
3. **Confirm your Nexus model option first** (see dashboard note below). Say the option you actually used: `Nexus Auto — open-weights-only` or `Nexus Auto — open + closed`.
4. Open browser tabs in advance:
   - `https://rights-autopilot.vercel.app/` (landing page)
   - `https://rights-autopilot.vercel.app/registry`
   - `https://rights-autopilot.vercel.app/registry/1000` (broker detail)
   - `https://rights-autopilot.vercel.app/tracker` (starts empty — tracker records are isolated per browser session; you'll create your own demo request by clicking **Mark as sent** during the recording)
5. Close notifications/other tabs; browser zoom 110–125%; **never show `api/.env` or your API key**.
6. Optional (local fallback only): delete the previous `walmart.com` lookup so the demo starts fresh:
   ```powershell
   cd D:\bUILD\api
   .\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('privacy_route.db'); c.execute('delete from lookups where domain=?', ('walmart.com',)); c.commit()"
   ```

---

## 0:00–0:25 — Homepage: who it’s for and the problem

**On screen:** Open `https://rights-autopilot.vercel.app/`. Slowly scroll from the hero headline to the lookup form.

**Talking points / sample narration:**
> Hi, I’m [your name], and this is Privacy Rights Autopilot, my Indie-track project. Consumers have privacy rights under CCPA and GDPR, but exercising them is hard: the privacy contact is buried, the policy is vague, and after you send a request, nobody tracks the deadline. That’s the problem I’m solving.

---

## 0:25–0:55 — Workflow + one real task you used Nexus in OpenCode to build

**On screen:** Briefly show your OpenCode session / the file `api/app/registry/audit.py` or `api/scripts/audit_registry.py` (or the `/registry` result) so judges see the work Nexus contributed to. Name the model option you actually used.

**Talking points / sample narration:**
> It finds the real privacy route for any company, drafts the request, tracks the legal clock, and proves what happened. I built it in OpenCode connected to Fireworks Nexus Auto, using [state your actual model option]. One real task I used Nexus for was building the registry audit worker: an async Python service that checks every broker’s published rights URL, follows redirects, parses HTML and PDFs, and scores publishing health. It checked 1,250 URLs across all 625 brokers in about 84 seconds.

---

## 0:55–2:35 — Run walmart.com live

**On screen and actions:**
1. On the landing page, type `walmart.com` (or click the `walmart.com` example chip). Keep **Right to know** and **Opt out of sale/share** checked, **California (CCPA/CPRA)** selected. Click **Find my privacy route**.
2. Let the **Agents** cards stream in live.
3. Point at **Right to know**: `Verified · Email`, `globalprivacy@wal-mart.com`, confidence, and the verbatim quote + source URL + checked date.
4. Click **Copy-ready request letter** to show the letter preview. Briefly mention **Fill details locally** keeps identifiers in the browser.
5. Point at **Opt out of sale/share**: `Verified · Toggle / link`, “Your Privacy Choices”, `https://www.walmart.com/privacyrequest`, and the steps.
6. Click **Mark as sent** on Right to know; wait for the toast.
7. Click **View tracker →** (or open `/tracker`) and show the new card with **Ack due**, **Response due**, and **Max response if extended** clocks.
8. Mention that if a deadline passes, an **Escalate** button appears and generates a follow-up + CPPA/AG complaint draft (no need to click it — the walmart request is on track).

**Talking points / sample narration:**
> Now let’s run a live lookup for walmart.com in California. I’ll keep Right to know and Opt out of sale/share checked and click Find my privacy route. Agents stream in as they crawl the footer, policy pages, and sitemap. For Right to know, it found globalprivacy@wal-mart.com, with the exact quote from Walmart’s privacy page, the source URL, and the date checked. This is the copy-ready request letter; I can fill in my details locally in the browser so they never go to the server. For Opt out of sale/share, it found the “Your Privacy Choices” link and the steps to opt out. Every route is verified, or the app says it couldn’t verify it. I’ll mark this request as sent. That opens the tracker and starts the CCPA clocks: ten business days to acknowledge, forty-five days to respond, and up to ninety if the company takes an extension. If a deadline passes, the tracker drafts a follow-up and a complaint to the California Privacy Protection Agency and the Attorney General. I can also save reply notes and mark it as replied.

---

## 2:35–3:25 — Broker registry + honest failure

**On screen and actions:**
1. Open `/registry`. Show the stat cards: **625 Registered brokers**, **166 Rights link is homepage**, **46 High self-reported denial**, **8 Slow self-reported response**, and “625 live-checked”.
2. Filter by **High self-reported denial** (or **Broken rights link**) to show the table update.
3. Open `https://rights-autopilot.vercel.app/registry/1000` (01Advertising Inc.) and show **Publishing health 100/100**, the subscores, self-reported metrics, and live-check evidence.
4. Briefly open `https://rights-autopilot.vercel.app/lookup/example.com?requests=know,optout` and show both requests as **Could not verify** with the official privacy page only — no invented draft.

**Talking points / sample narration:**
> This is the California Data Broker Publishing Index. It pulls all 625 brokers from the official CPPA registry and live-checks their published websites and rights links. We found 166 rights links that just point to the homepage and 223 non-200 responses. Each broker gets a transparent publishing-health score and self-reported response metrics. Here’s one broker’s detail page with the health breakdown and live-check evidence. And when the app can’t verify a route — for example example.com — it doesn’t guess or invent a draft. It shows the official privacy page and says it could not verify a route.

---

## 3:25–4:00 — “My favorite feature about Fireworks Nexus is…” + close

**On screen:** Back to the landing page or a clean end card with the repo URL. Overlay: `github.com/rheemb/privacy-rights-autopilot`.

**Talking points / sample narration:**
> My favorite feature about Fireworks Nexus is Nexus Auto. It routes each turn to the right model, and the ultra-fast open-weight models made it fast to build and test. For example, I used it in OpenCode to build the 625-broker audit worker and the streaming lookup pipeline; the runtime extraction step also calls Nexus Auto with strict quote validation, so anything not backed by a verbatim quote is dropped. The code is open-source at github.com/rheemb/privacy-rights-autopilot. Thanks for watching.

---

## Dashboard items to complete before submitting

1. **Project details + GitHub link:** name `Privacy Rights Autopilot`, repo `https://github.com/rheemb/privacy-rights-autopilot`, description: “Privacy Rights Autopilot helps consumers find verified privacy request channels, draft requests, and track response deadlines.” Disclose the prior docx exploration and material AI assistance.
2. **Resolve the Nexus model category:** the dashboard says Open only, but your Nexus chart shows Closed models too. Check the actual OpenCode sessions used for this project. If closed models were used, update the application to **Open + closed** if allowed, or ask in **#nexus** before confirming.
3. **Record and select the judging demo** in the website Demo tab (~4 minutes, human voice, 5-minute cap, one take).
4. **Private Nexus proof:** Nexus Account ID + short note about the specific build task (e.g., registry audit worker / 625-broker index) + two screenshots: **Analytics → Usage** (build-week dates, total tokens, model names) and **Savings** (last seven days, savings, spend). Keep the account ID visible; redact email, API keys, and billing details. Add LinkedIn/X/Discord profiles or mark none.
5. **Review:** select **I’m ready to submit** → **Submit**.
6. **Optional:** a ~1-minute clip in Discord `#show-your-build` is a community showcase only — it is **not** the judging video. You can skip it.

**Corrected deadline:** Sunday Dec 20, 8:59 PM Pacific / 11:59 PM Eastern / Monday Dec 21, 04:59 UTC.
