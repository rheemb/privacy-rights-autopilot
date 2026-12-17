from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx  # noqa: E402

from app.lookup.crawler import TIMEOUT_SECONDS, USER_AGENT, discover_pages  # noqa: E402
from app.lookup.llm import _find_page_and_quote, llm_extract_candidates  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("domain")
    parser.add_argument("--requests", default="know,optout")
    args = parser.parse_args()
    headers = {"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"}
    async with httpx.AsyncClient(
        headers=headers,
        timeout=httpx.Timeout(TIMEOUT_SECONDS, connect=5.0),
        follow_redirects=True,
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=10),
    ) as client:
        discovery = await discover_pages(client, args.domain, max_pages=6, concurrency=5)
    pages = discovery["pages"]
    print("pages:", [p.url for p in pages])
    candidates = await llm_extract_candidates(pages, args.requests.split(","))
    print(json.dumps(candidates, indent=2))
    for candidate in candidates:
        page, quote = _find_page_and_quote(pages, candidate.get("evidence_quote", ""))
        print(
            "CHECK",
            candidate.get("request_type"),
            "page=",
            bool(page),
            "quote=",
            bool(quote),
            "value=",
            candidate.get("route_value"),
        )


if __name__ == "__main__":
    asyncio.run(main())
