# Audit Spot Check

Generated: 2026-12-17 02:09 UTC

## Consistency checks (all 625 brokers)

- Brokers: 625
- Link checks: 1250 (expected 1,250 = 2 per broker)
- Brokers missing a website or rights check: 0
- Publishing-health score mismatches (total != sum of subscores): 0
- Rights checks missing checked_at: 0
- Rights links 200: 374
- Rights links non-200: 223
- Rights check errors (network/timeout): 28
- Rights pages with consumer-rights language: 346

## 20-broker sample (evenly spaced across sorted registry)

| Broker | Rights status | Language found | Publishing health | Checked (UTC) |
|---|---|---|---|---|
| 01Advertising Inc. | 200 | true | 100/100 | 2026-12-15 |
| Alphonso Inc. | 403 | false | 15/100 | 2026-12-15 |
| Babel Street, Inc. | 200 | true | 100/100 | 2026-12-15 |
| Catalina Marketing Corporation | 200 | true | 90/100 | 2026-12-15 |
| Converge Marketing LLC | 200 | true | 100/100 | 2026-12-15 |
| Dealfront Group GmbH | 200 | true | 90/100 | 2026-12-15 |
| Epsilon Data Management, LLC | 200 | true | 100/100 | 2026-12-15 |
| Foursquare Labs, Inc. | 200 | true | 90/100 | 2026-12-15 |
| Hunt Club Inc | 200 | true | 90/100 | 2026-12-15 |
| JMR Media Consulting, Inc. | 200 | false | 75/100 | 2026-12-15 |
| Live Data Technologies, Inc. | 200 | true | 100/100 | 2026-12-15 |
| Minerva BI Inc | 200 | false | 75/100 | 2026-12-15 |
| Onfocus SAS | 200 | true | 90/100 | 2026-12-15 |
| Postie, Inc | 403 | false | 25/100 | 2026-12-15 |
| Redmob LLC | 200 | false | 65/100 | 2026-12-15 |
| Sharethrough | 200 | true | 90/100 | 2026-12-15 |
| Swoop.com Inc | 403 | false | 25/100 | 2026-12-15 |
| TruthFinder, LLC | 403 | false | 15/100 | 2026-12-15 |
| WURL, LLC | 403 | false | 25/100 | 2026-12-15 |
| xAd, Inc. | 403 | false | 25/100 | 2026-12-15 |

## Notes

- Publishing health is a factual link-health/completeness heuristic, not a legal compliance verdict.
- Self-reported metrics come from the CPPA registry filing and are not independently verified.
- Non-200 includes 403/404/redirect-loop responses observed at audit time; errors are network/timeout failures.
