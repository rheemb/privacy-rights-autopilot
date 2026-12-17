from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
WEB = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8000"


def main() -> None:
    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, ok, detail))
        print(("PASS" if ok else "FAIL"), name, detail)

    with httpx.Client(timeout=60.0, follow_redirects=True) as client:
        # 1. Pages
        for path in ["/", "/lookup/walmart.com?requests=know,optout", "/registry", "/registry/1000", "/tracker", "/methodology"]:
            try:
                res = client.get(WEB + path)
                ok = res.status_code == 200 and "Privacy Rights Autopilot" in res.text
                check(f"page {path}", ok, f"status={res.status_code} bytes={len(res.content)}")
            except Exception as exc:
                check(f"page {path}", False, str(exc))

        # 2. SSE through Next proxy (example.com: fast, honest failure)
        agent_events = 0
        saw_result = False
        saw_done = False
        try:
            with client.stream("GET", WEB + "/api/lookup/stream", params={"domain": "example.com", "requests": "know,optout", "jurisdiction": "CA"}) as res:
                content_type = res.headers.get("content-type", "")
                event_name = None
                for line in res.iter_lines():
                    if line.startswith("event:"):
                        event_name = line.split(":", 1)[1].strip()
                    elif line.startswith("data:"):
                        if event_name == "agent":
                            agent_events += 1
                        elif event_name == "result":
                            saw_result = True
                        elif event_name == "done":
                            saw_done = True
            check("SSE through Next proxy", agent_events >= 6 and saw_result and saw_done, f"agents={agent_events} result={saw_result} done={saw_done} content-type={content_type}")
        except Exception as exc:
            check("SSE through Next proxy", False, str(exc))

        # 3. Saved lookup + PDF export
        try:
            saved = client.get(WEB + "/api/lookup/saved", params={"domain": "walmart.com"}).json()
            lookup_id = saved["id"]
            pdf = client.get(WEB + f"/api/lookup/{lookup_id}/export.pdf")
            check("PDF export via proxy", pdf.status_code == 200 and pdf.content.startswith(b"%PDF"), f"status={pdf.status_code} bytes={len(pdf.content)} type={pdf.headers.get('content-type')}")
        except Exception as exc:
            check("PDF export via proxy", False, str(exc))

        # 4. Tracker flow: create -> list -> notes -> escalation -> reply
        created_id = None
        try:
            created = client.post(
                WEB + "/api/requests",
                json={"company": "walkthrough-test.example", "request_type": "know", "jurisdiction": "CA", "sent_at": "2026-12-15T12:00:00Z"},
            ).json()
            created_id = created["id"]
            keys = [c["key"] for c in created["clocks"]]
            check("POST /api/requests", created["status"] == "sent" and keys == ["ack", "response", "extension"], f"id={created_id} clocks={keys}")
            listed = client.get(WEB + "/api/requests").json()
            check("GET /api/requests", any(item["id"] == created_id for item in listed["items"]), f"count={len(listed['items'])}")
            updated = client.patch(WEB + f"/api/requests/{created_id}", json={"notes": "Walkthrough note"}).json()
            check("PATCH notes", updated["notes"] == "Walkthrough note", f"notes={updated['notes']}")
            esc = client.get(WEB + f"/api/requests/{created_id}/escalation").json()
            check("GET escalation", "Complaint draft" in esc["body"] and "walkthrough-test.example" in esc["body"], f"bytes={len(esc['body'])}")
            replied = client.post(WEB + f"/api/requests/{created_id}/reply", json={"notes": "Replied"}).json()
            check("POST reply", replied["status"] == "replied" and replied["overdue"] is False, f"status={replied['status']}")
        except Exception as exc:
            check("tracker flow", False, str(exc))

        # 5. Registry endpoints through proxy
        try:
            summary = client.get(WEB + "/api/registry/summary").json()
            check("registry summary", summary["total_brokers"] == 625 and summary["audited_brokers"] == 625, f"audited={summary['audited_brokers']} broken={summary['broken_rights_links']}")
            listing = client.get(WEB + "/api/registry", params={"limit": 2, "status": "high_denial"}).json()
            check("registry filter", listing["total"] >= 1 and len(listing["items"]) <= 2, f"total={listing['total']}")
            detail = client.get(WEB + "/api/registry/1000").json()
            check("registry detail", detail["name"] == "01Advertising Inc." and detail["publishing_health"]["total"] == 100, f"name={detail['name']} health={detail['publishing_health']['total']}")
        except Exception as exc:
            check("registry endpoints", False, str(exc))

    passed = sum(1 for _, ok, _ in results if ok)
    out = ROOT.parent / "docs" / "walkthrough-check.md"
    lines = [
        "# End-to-End Walkthrough Check",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} · {passed}/{len(results)} checks passed",
        "",
        "| Check | Result | Detail |",
        "|---|---|---|",
    ]
    for name, ok, detail in results:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail.replace('|', '/')} |")
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- The browser tool was unavailable in this session; this is an HTTP-level walkthrough of every page and API flow.",
            "- `walkthrough-test.example` is a test record; remove it from the local DB if desired.",
            "- General information, not legal advice.",
            "",
        ]
    )
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")
    if created_id is not None:
        print(f"created_id={created_id}")


if __name__ == "__main__":
    main()
