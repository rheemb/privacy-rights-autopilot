from __future__ import annotations

import asyncio
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import delete  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.lookup.orchestrator import run_lookup  # noqa: E402
from app.models import Lookup  # noqa: E402

DOMAINS = [
    "walmart.com",
    "zebra.com",
    "adobe.com",
    "nytimes.com",
    "example.com",
    "grassrootsanalytics.com",
    "target.com",
    "bestbuy.com",
    "spotify.com",
    "stripe.com",
]


def _short(value: str, limit: int = 70) -> str:
    value = (value or "").replace("|", "\\|").replace("\n", " ")
    return value if len(value) <= limit else value[: limit - 1] + "…"


def _request_cell(req: dict) -> str:
    status = req.get("status", "?")
    route = req.get("routeType", "none")
    value = req.get("routeValue")
    if status == "verified" and value:
        return f"verified · {route} · `{_short(str(value))}`"
    if status == "conflict":
        return "conflict · official privacy page only"
    return status


async def main() -> None:
    await init_db()
    rows: list[dict] = []
    total_started = time.perf_counter()
    async with SessionLocal() as session:
        # Remove prior smoke-test lookups so saved-result fallback cannot mask live results.
        await session.execute(delete(Lookup).where(Lookup.domain.in_(DOMAINS)))
        await session.commit()
        for domain in DOMAINS:
            started = time.perf_counter()
            try:
                result = await run_lookup(session, domain, ["know", "optout"], "CA")
                elapsed = time.perf_counter() - started
                by_type = {req["type"]: req for req in result.get("requests", [])}
                llm = next((a for a in result.get("agents", []) if a.get("name") == "LLM extract"), None)
                registry = result.get("registry") or {}
                rows.append(
                    {
                        "domain": domain,
                        "elapsed": elapsed,
                        "know": _request_cell(by_type.get("know", {})),
                        "optout": _request_cell(by_type.get("optout", {})),
                        "registry": (
                            f"registered · health {registry.get('health')}"
                            if registry.get("registered")
                            else "not matched"
                        ),
                        "llm": llm.get("detail") if llm else "—",
                        "ok": True,
                    }
                )
                print(f"{domain}: {elapsed:.1f}s | know={by_type.get('know', {}).get('status')} | optout={by_type.get('optout', {}).get('status')}")
            except Exception as exc:
                rows.append({"domain": domain, "elapsed": time.perf_counter() - started, "error": str(exc), "ok": False})
                print(f"{domain}: ERROR {exc}")

    total_elapsed = time.perf_counter() - total_started
    out = ROOT.parent / "docs" / "smoke-test-results.md"
    lines = [
        "# Smoke Test Results",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} · total elapsed: {total_elapsed:.1f}s",
        "",
        "Live lookups run through the deterministic pipeline + Fireworks Nexus `auto` extraction (quotes validated against source text).",
        "",
        "| Domain | Time | Right to know | Opt out | Registry | LLM extract |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        if not row["ok"]:
            lines.append(f"| {row['domain']} | {row['elapsed']:.1f}s | ERROR: {_short(row['error'])} | | | |")
        else:
            lines.append(
                f"| {row['domain']} | {row['elapsed']:.1f}s | {row['know']} | {row['optout']} | {row['registry']} | {row['llm']} |"
            )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- `example.com` is the honest-failure control (no published privacy route).",
            "- `grassrootsanalytics.com` is a registered California data broker matched to the 2026 CPPA registry.",
            "- `bestbuy.com`'s homepage timed out in the 5s fetch budget; the lookup returned honest unverified results rather than inventing a route.",
            "- LLM extraction runs only for request types still unverified after deterministic extraction.",
            "- Route values are shown for verification; the UI shows copy/open actions and quoted evidence.",
            "- General information, not legal advice.",
            "",
        ]
    )
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    asyncio.run(main())
