from __future__ import annotations

import asyncio
import time
import uuid
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone
from typing import Any, Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..db import SessionLocal
from ..models import Lookup, RegistryBroker, RegistryLinkCheck, RegistryMetric
from ..registry.score import score_publishing_health
from .crawler import TIMEOUT_SECONDS, USER_AGENT, discover_pages, fetch_raw, normalize_domain
from .extract import apply_conflicts, extract_requests, merge_saved_requests
from .llm import llm_extract_candidates, merge_llm_candidates

VALID_REQUESTS = {"know", "delete", "correct", "optout"}

SOLD_FIELDS = [
    ("sold_foreign_actor", "Foreign actor"),
    ("sold_federal_gov", "Federal government"),
    ("sold_state_govs", "State governments"),
    ("sold_law_enforcement", "Law enforcement"),
    ("sold_genai", "GenAI developer"),
]


def format_date(dt: datetime) -> str:
    return dt.strftime("%b %d, %Y").replace(" 0", " ")


async def registry_card(session: AsyncSession, domain: str, year: int = 2026) -> dict[str, Any]:
    brokers = (await session.execute(select(RegistryBroker).where(RegistryBroker.year == year))).scalars().all()
    match = next((b for b in brokers if b.website_domain == domain or b.rights_domain == domain), None)
    empty_metrics = {"fulfillmentRate": None, "denialRate": None, "medianDays": None, "deleteTotal": None}
    if match is None:
        return {
            "registered": False,
            "name": "",
            "health": None,
            "dropCovered": False,
            "metrics": empty_metrics,
            "brokerId": None,
            "soldTo": [],
        }

    metric = (
        await session.execute(
            select(RegistryMetric).where(RegistryMetric.broker_id == match.broker_id, RegistryMetric.year == year)
        )
    ).scalars().first()
    checks = (
        await session.execute(
            select(RegistryLinkCheck)
            .where(RegistryLinkCheck.broker_id == match.broker_id, RegistryLinkCheck.year == year)
            .order_by(RegistryLinkCheck.checked_at.desc())
        )
    ).scalars().all()
    rights = next((c for c in checks if c.kind == "rights"), None)
    website = next((c for c in checks if c.kind == "website"), None)
    health: Optional[int] = None
    if rights is not None or website is not None:
        score = score_publishing_health(
            rights_status=rights.http_status if rights else None,
            rights_language_found=bool(rights and rights.language_found),
            email=match.email,
            email_domain_matches=bool(match.email and match.website_domain and not match.email_domain_mismatch),
            website_status=website.http_status if website else None,
            rights_is_homepage=match.rights_is_homepage,
        )
        health = score.total
    sold_to = [label for field, label in SOLD_FIELDS if getattr(match, field)]
    return {
        "registered": True,
        "name": match.name,
        "health": health,
        "dropCovered": True,
        "metrics": {
            "fulfillmentRate": metric.fulfillment_rate if metric else None,
            "denialRate": metric.denial_rate if metric else None,
            "medianDays": metric.delete_median_days if metric else None,
            "deleteTotal": metric.delete_total if metric else None,
        },
        "brokerId": match.broker_id,
        "soldTo": sold_to,
    }


async def verify_routes(
    client: httpx.AsyncClient,
    requests: list[dict[str, Any]],
    semaphore: asyncio.Semaphore,
) -> int:
    verified_count = 0
    checked_urls: dict[str, Optional[int]] = {}
    for request in requests:
        if request.get("status") != "verified":
            continue
        route_type = request.get("routeType")
        if route_type in ("toggle", "web_form") and request.get("routeValue"):
            url = request["routeValue"]
            if url not in checked_urls:
                fetched = await fetch_raw(client, url, semaphore)
                checked_urls[url] = fetched["http_status"] if not fetched["error"] else None
            status = checked_urls[url]
            if status is not None and 200 <= status < 400:
                verified_count += 1
                continue
            privacy = request["evidence"][0]["sourceUrl"] if request.get("evidence") else None
            request["status"] = "unverified"
            request["routeType"] = "none"
            request["confidence"] = "low"
            request.pop("routeValue", None)
            request.pop("routeLabel", None)
            request.pop("steps", None)
            request.pop("letter", None)
            request["evidence"] = []
            if privacy:
                request["officialPrivacyPage"] = privacy
        else:
            verified_count += 1
    return verified_count


async def run_lookup(
    session: AsyncSession,
    domain: str,
    request_types: list[str],
    jurisdiction: str = "CA",
    lookup_id: Optional[str] = None,
    on_event: Optional[Callable[[dict[str, Any]], Awaitable[None]]] = None,
) -> dict[str, Any]:
    normalized = normalize_domain(domain)
    if not normalized:
        raise ValueError("A company domain is required")
    selected = [r for r in request_types if r in VALID_REQUESTS] or ["know", "optout"]
    lookup_id = lookup_id or str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    checked_at = format_date(now)
    agents: list[dict[str, Any]] = []

    async def emit(name: str, detail: str, ms: Optional[int] = None, status: str = "done") -> None:
        event: dict[str, Any] = {"name": name, "status": status, "detail": detail}
        if ms is not None:
            event["ms"] = ms
        agents.append(event)
        if on_event is not None:
            await on_event({"type": "agent", "data": event})

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    timeout = httpx.Timeout(TIMEOUT_SECONDS, connect=3.0)
    limits = httpx.Limits(max_connections=10, max_keepalive_connections=10)

    async with httpx.AsyncClient(headers=headers, timeout=timeout, follow_redirects=True, limits=limits) as client:
        crawl_started = time.perf_counter()
        discovery = await discover_pages(client, normalized, max_pages=6, concurrency=7)
        crawl_ms = int((time.perf_counter() - crawl_started) * 1000)
        home = discovery["home"]
        pages = discovery["pages"]

        await emit(
            "Home crawl",
            f"{discovery['links_found']} links found" if not home.error else (home.error or "fetch failed"),
            home.elapsed_ms,
            status="done" if not home.error else "failed",
        )
        await emit("Policy crawl", f"{len(pages)} pages fetched", crawl_ms)
        await emit("Sitemap", discovery["sitemap_detail"])
        await emit("Wayback", "not needed (live pages fetched)" if pages else "no live pages")

        registry_started = time.perf_counter()
        registry = await registry_card(session, normalized)
        await emit(
            "Registry match",
            "registered broker" if registry["registered"] else "no registry match",
            int((time.perf_counter() - registry_started) * 1000),
        )

        extract_started = time.perf_counter()
        requests = extract_requests(pages, normalized, selected, jurisdiction, checked_at)
        verified_now = sum(1 for r in requests if r.get("status") == "verified")
        await emit(
            "Extract",
            f"{verified_now} verified / {len(requests)} requested",
            int((time.perf_counter() - extract_started) * 1000),
        )

        if settings.fireworks_api_key:
            unverified_types = [r["type"] for r in requests if r.get("status") != "verified"]
            if unverified_types:
                llm_started = time.perf_counter()
                try:
                    candidates = await llm_extract_candidates(pages, unverified_types)
                    requests = merge_llm_candidates(
                        requests, candidates, pages, selected, jurisdiction, normalized, checked_at
                    )
                    merged_count = sum(1 for r in requests if r.get("llmAssisted"))
                    await emit(
                        "LLM extract",
                        f"{len(candidates)} candidate(s), {merged_count} merged",
                        int((time.perf_counter() - llm_started) * 1000),
                    )
                except Exception:
                    await emit(
                        "LLM extract",
                        "unavailable — deterministic fallback kept",
                        int((time.perf_counter() - llm_started) * 1000),
                        status="failed",
                    )
            else:
                await emit("LLM extract", "not needed (all requested routes verified)")

        requests = apply_conflicts(requests, pages, registry, checked_at)
        conflict_count = sum(1 for r in requests if r.get("status") == "conflict")
        await emit("Conflict check", f"{conflict_count} conflict(s) flagged" if conflict_count else "no conflicts")

        verify_started = time.perf_counter()
        verified = await verify_routes(client, requests, asyncio.Semaphore(5))
        await emit("Verify", f"{verified} routes verified", int((time.perf_counter() - verify_started) * 1000))

        letter_started = time.perf_counter()
        letter_count = sum(1 for r in requests if r.get("letter"))
        await emit(
            "Letter",
            f"{letter_count} draft(s) ready" if letter_count else "no written route",
            int((time.perf_counter() - letter_started) * 1000),
        )

    saved_any = False
    previous = (
        await session.execute(
            select(Lookup)
            .where(
                Lookup.domain == normalized,
                Lookup.id != lookup_id,
                Lookup.jurisdiction == jurisdiction,
            )
            .order_by(Lookup.created_at.desc())
        )
    ).scalars().first()
    if previous is not None and previous.result:
        requests, saved_any = merge_saved_requests(requests, previous.result)
        if saved_any:
            await emit("Saved fallback", "showing last checked result(s) where live lookup could not verify")

    result = {
        "id": lookup_id,
        "domain": normalized,
        "jurisdiction": jurisdiction,
        "checkedAt": checked_at,
        "agents": agents,
        "requests": requests,
        "registry": registry,
        "savedFallback": saved_any,
    }

    existing = await session.get(Lookup, lookup_id)
    if existing is None:
        session.add(
            Lookup(
                id=lookup_id,
                domain=normalized,
                request_types=selected,
                jurisdiction=jurisdiction,
                status="done",
                created_at=now,
                finished_at=datetime.now(timezone.utc),
                result=result,
            )
        )
    else:
        existing.domain = normalized
        existing.request_types = selected
        existing.jurisdiction = jurisdiction
        existing.status = "done"
        existing.finished_at = datetime.now(timezone.utc)
        existing.result = result
    await session.commit()
    return result


async def stream_lookup(domain: str, request_types: list[str], jurisdiction: str = "CA"):
    """Yield SSE-ready events while running a lookup in a dedicated session."""
    queue: asyncio.Queue[Optional[dict[str, Any]]] = asyncio.Queue()

    async def on_event(event: dict[str, Any]) -> None:
        await queue.put(event)

    async def runner() -> None:
        try:
            async with SessionLocal() as session:
                result = await run_lookup(session, domain, request_types, jurisdiction, on_event=on_event)
            await queue.put({"type": "result", "data": result})
            await queue.put({"type": "done", "data": {"id": result["id"]}})
        except Exception as exc:  # surface a clean SSE error event
            await queue.put({"type": "error", "data": {"message": str(exc)}})
        finally:
            await queue.put(None)

    task = asyncio.create_task(runner())
    try:
        while True:
            item = await queue.get()
            if item is None:
                break
            yield item
    finally:
        await task
