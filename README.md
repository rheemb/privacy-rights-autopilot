# Privacy Rights Autopilot

Built for the **Fireworks Ultra-fast Buildathon** (Indie track, Dec 2026).

[Live app](https://ca-privacy-rights.vercel.app/) · [California Data Broker Index](https://ca-privacy-rights.vercel.app/registry)

Most companies publish a privacy request channel somewhere — a buried email, a form, a "Your Privacy Choices" toggle. Privacy Rights Autopilot finds it, shows the exact source and wording, and helps you follow through.

## What it does

- **Lookup** — enter a company domain and pick what you want: right to know, delete, correct, or opt out. Agents crawl the site (homepage, footer, privacy policy, policy hubs, sitemap, PDFs) and return a verified route with a verbatim quote, source URL, and checked date. If nothing qualifies, it says so instead of guessing.
- **Draft** — copy-ready CCPA/CPRA or GDPR request letters. You fill in your details in the browser and send through the company's official channel.
- **Track** — mark a request as sent and get the legal deadline clocks (CCPA: 10 business days to acknowledge, 45 days to respond, up to 90 with extension), reply notes, and an escalation draft if a company ignores you.
- **Prove** — every result keeps its evidence and exports to PDF.
- **California Data Broker Index** — all 625 registered data brokers from the 2026 CPPA registry, live-checked for broken or homepage-only rights links, with publishing-health scores, self-reported response metrics, filters, and CSV export.

## Why we built this

Privacy laws give people real rights over their data, but exercising them is still manual work: find the right form or email, work out what to say, send it, and remember when a reply is due. That gets harder as more tools, agents, and data brokers collect and share information about us.

Browser opt-out signals make one choice easier. Seeing, deleting, or correcting your data still means contacting the company directly. Privacy Rights Autopilot handles the part that comes before and after that message — finding the published channel, showing the evidence, and tracking the deadline.

## Notes

- Personal details in the request draft stay in your browser. Tracker records are stored server-side and scoped to an anonymous browser session.
- General information, not legal advice. The app never submits requests for you.

Built for the Fireworks Ultra-fast Buildathon (Indie track).
