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

from app.config import settings  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.registry.ingest import ingest_registry  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest the CPPA data broker registry CSV.")
    parser.add_argument("--file", default=None, help="Local CSV path (optional; otherwise fetch URL).")
    parser.add_argument("--url", default=settings.registry_csv_url)
    parser.add_argument("--year", type=int, default=settings.registry_year)
    args = parser.parse_args()

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8-sig")
        source_url = args.url
    else:
        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
            response = await client.get(args.url)
            response.raise_for_status()
            text = response.text
        source_url = args.url

    await init_db()
    async with SessionLocal() as session:
        stats = await ingest_registry(session, text, year=args.year, source_url=source_url)

    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
