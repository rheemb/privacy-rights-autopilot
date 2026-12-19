# End-to-End Walkthrough Check

Generated: 2026-12-19 05:38 UTC · 16/16 checks passed

| Check | Result | Detail |
|---|---|---|
| page / | PASS | status=200 bytes=44175 |
| page /lookup/walmart.com?requests=know,optout | PASS | status=200 bytes=19936 |
| page /registry | PASS | status=200 bytes=22754 |
| page /registry/1000 | PASS | status=200 bytes=48010 |
| page /tracker | PASS | status=200 bytes=16602 |
| page /methodology | PASS | status=200 bytes=34542 |
| SSE through Next proxy | PASS | agents=10 result=True done=True content-type=text/event-stream; charset=utf-8 |
| PDF export via proxy | PASS | status=200 bytes=3944 type=application/pdf |
| POST /api/requests | PASS | id=3 clocks=['ack', 'response', 'extension'] |
| GET /api/requests | PASS | count=3 |
| PATCH notes | PASS | notes=Walkthrough note |
| GET escalation | PASS | bytes=977 |
| POST reply | PASS | status=replied |
| registry summary | PASS | audited=625 broken=223 |
| registry filter | PASS | total=46 |
| registry detail | PASS | name=01Advertising Inc. health=100 |

## Notes

- The browser tool was unavailable in this session; this is an HTTP-level walkthrough of every page and API flow.
- `walkthrough-test.example` is a test record; remove it from the local DB if desired.
- General information, not legal advice.
