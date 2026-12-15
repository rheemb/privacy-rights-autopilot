from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.db import SessionLocal, init_db  # noqa: E402
from app.lookup.orchestrator import run_lookup  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run a live lookup for one domain (manual test).")
    parser.add_argument("domain")
    parser.add_argument("--requests", default="know,optout")
    parser.add_argument("--jurisdiction", default="CA")
    args = parser.parse_args()

    await init_db()
    async with SessionLocal() as session:
        result = await run_lookup(session, args.domain, args.requests.split(","), args.jurisdiction)
    print(json.dumps(result, indent=2)[:12000])


if __name__ == "__main__":
    asyncio.run(main())
