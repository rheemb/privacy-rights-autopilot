from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import settings  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.registry.audit import audit_registry  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser(description="Live-check published broker websites and rights URLs.")
    parser.add_argument("--year", type=int, default=settings.registry_year)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--concurrency", type=int, default=20)
    args = parser.parse_args()

    await init_db()
    async with SessionLocal() as session:
        stats = await audit_registry(session, year=args.year, limit=args.limit, concurrency=args.concurrency)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
