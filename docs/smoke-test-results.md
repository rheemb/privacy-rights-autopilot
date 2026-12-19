# Smoke Test Results

Generated: 2026-12-19 05:37 UTC · total elapsed: 33.0s

Live lookups run through the deterministic pipeline + Fireworks Nexus `auto` extraction (quotes validated against source text).

| Domain | Time | Right to know | Opt out | Registry | LLM extract |
|---|---|---|---|---|---|
| walmart.com | 1.7s | verified · email · `globalprivacy@wal-mart.com` | verified · toggle · `https://www.walmart.com/privacyrequest` | not matched | not needed (all requested routes verified) |
| zebra.com | 1.9s | verified · email · `privacy@zebra.com` | verified · toggle · `https://www.zebra.com/us/en/about-zebra/company-information/legal/you…` | not matched | not needed (all requested routes verified) |
| adobe.com | 3.1s | unverified | verified · toggle · `https://www.adobe.com/privacy/opt-out.html` | not matched | 0 candidate(s), 0 merged |
| nytimes.com | 2.9s | unverified | verified · email · `privacy@nytimes.com` | not matched | 0 candidate(s), 0 merged |
| example.com | 2.1s | unverified | unverified | not matched | 0 candidate(s), 0 merged |
| grassrootsanalytics.com | 3.1s | unverified | verified · toggle · `https://www.grassrootsanalytics.com/california-consumer-privacy-act-c…` | registered · health 100 | 0 candidate(s), 0 merged |
| target.com | 2.7s | verified · email · `privacy.request@target.com` | verified · toggle · `https://www.target.com/guest-privacy` | not matched | not needed (all requested routes verified) |
| bestbuy.com | 10.6s | unverified | unverified | not matched | 0 candidate(s), 0 merged |
| spotify.com | 3.2s | unverified | unverified | not matched | 1 candidate(s), 0 merged |
| stripe.com | 1.7s | verified · email · `privacy@stripe.com` | verified · toggle · `https://privacy.stripe.com/` | not matched | not needed (all requested routes verified) |

## Notes

- `example.com` is the honest-failure control (no published privacy route).
- `grassrootsanalytics.com` is a registered California data broker matched to the 2026 CPPA registry.
- `bestbuy.com`'s homepage timed out in the 5s fetch budget; the lookup returned honest unverified results rather than inventing a route.
- LLM extraction runs only for request types still unverified after deterministic extraction.
- Route values are shown for verification; the UI shows copy/open actions and quoted evidence.
- General information, not legal advice.
