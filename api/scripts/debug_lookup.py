from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.lookup.crawler import TIMEOUT_SECONDS, USER_AGENT, discover_pages  # noqa: E402
from app.lookup.extract import extract_requests  # noqa: E402
from app.lookup.orchestrator import run_lookup  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("domain")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    headers = {"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"}
    started = time.perf_counter()
    async with httpx.AsyncClient(
        headers=headers,
        timeout=httpx.Timeout(TIMEOUT_SECONDS, connect=3.0),
        follow_redirects=True,
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=10),
    ) as client:
        discovery = await discover_pages(client, args.domain, max_pages=6, concurrency=5)
    print(f"discovery: {time.perf_counter() - started:.1f}s; sitemap={discovery['sitemap_detail']}")
    pages = discovery["pages"]
    for page in pages:
        print(f"- {page.url} | {page.elapsed_ms}ms | emails={page.emails[:4]} | forms={[f.action for f in page.forms][:3]}")
        print(f"  links: {[(l.text[:30], l.url[:90], l.score) for l in page.links[:6]]}")
    requests = extract_requests(pages, args.domain, ["know", "optout"], "CA", "Dec 16, 2026")
    print(json.dumps(requests, indent=2)[:3000])

    if args.full:
        await init_db()
        started = time.perf_counter()
        async with SessionLocal() as session:
            result = await run_lookup(session, args.domain, ["know", "optout"], "CA")
        print(f"full lookup: {time.perf_counter() - started:.1f}s")
        for agent in result["agents"]:
            print("  agent:", agent)
        for req in result["requests"]:
            print("  req:", req["type"], req["status"], req.get("routeType"), req.get("routeValue"))


if __name__ == "__main__":
    asyncio.run(main())
