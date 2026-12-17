from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.lookup.orchestrator import run_lookup  # noqa: E402
from app.models import Lookup  # noqa: E402


async def main() -> None:
    await init_db()
    domain = "example.com"
    async with SessionLocal() as session:
        first = await run_lookup(session, domain, ["know", "optout"], "CA")
        print("first live:", [(r["type"], r["status"]) for r in first["requests"]])

        # Simulate a previously verified route stored on Dec 10, 2026.
        row = (
            await session.execute(
                select(Lookup).where(Lookup.id == first["id"])
            )
        ).scalars().first()
        assert row is not None and row.result is not None
        result = dict(row.result)
        requests = [dict(r) for r in result["requests"]]
        for req in requests:
            if req["type"] == "know":
                req.update(
                    {
                        "status": "verified",
                        "routeType": "email",
                        "routeValue": "privacy@example.com",
                        "confidence": "medium",
                        "evidence": [
                            {
                                "sourceUrl": "https://example.com/privacy",
                                "sourceType": "Privacy policy",
                                "quote": "You may request access by emailing privacy@example.com.",
                                "checkedAt": "Dec 10, 2026",
                            }
                        ],
                    }
                )
        result["requests"] = requests
        result["checkedAt"] = "Dec 10, 2026"
        row.result = result
        await session.commit()

        second = await run_lookup(session, domain, ["know", "optout"], "CA")
        by_type = {r["type"]: r for r in second["requests"]}
        print("second live:", [(r["type"], r["status"]) for r in second["requests"]])
        print("savedFallback:", second.get("savedFallback"))
        print("know saved:", by_type["know"].get("saved"), "checked:", by_type["know"].get("savedCheckedAt"))


if __name__ == "__main__":
    asyncio.run(main())
