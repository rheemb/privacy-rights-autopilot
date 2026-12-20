from __future__ import annotations

import httpx

BASE = "http://127.0.0.1:8000"


def main() -> None:
    with httpx.Client(base_url=BASE, timeout=15.0) as client:
        created = client.post(
            "/api/requests",
            headers={"X-Session-Id": "session-a"},
            json={"company": "iso-test.example", "request_type": "know", "jurisdiction": "CA"},
        )
        print("create A:", created.status_code)
        created.raise_for_status()
        request_id = created.json()["id"]

        list_a = client.get("/api/requests", headers={"X-Session-Id": "session-a"}).json()["items"]
        list_b = client.get("/api/requests", headers={"X-Session-Id": "session-b"}).json()["items"]
        print("list A sees created:", any(item["id"] == request_id for item in list_a), "count:", len(list_a))
        print("list B sees created:", any(item["id"] == request_id for item in list_b), "count:", len(list_b))

        patch_b = client.patch(
            f"/api/requests/{request_id}",
            headers={"X-Session-Id": "session-b"},
            json={"notes": "should fail"},
        )
        print("patch by B status:", patch_b.status_code)

        no_header = client.get("/api/requests")
        print("list without header status:", no_header.status_code)

        assert any(item["id"] == request_id for item in list_a)
        assert not any(item["id"] == request_id for item in list_b)
        assert patch_b.status_code == 404
        assert no_header.status_code == 400
        print("SESSION ISOLATION OK")


if __name__ == "__main__":
    main()
