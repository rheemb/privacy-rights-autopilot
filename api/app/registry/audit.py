from __future__ import annotations

import asyncio
import hashlib
import re
import time
from datetime import datetime, timezone
from typing import Any, Optional
from urllib.parse import urlparse

import httpx
import pymupdf
from selectolax.lexbor import LexborHTMLParser
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import RegistryBroker, RegistryLinkCheck

USER_AGENT = "PrivacyRightsAutopilot/0.1 (research crawler; respectful; contact via project repo)"
MAX_BYTES = 1_500_000
TIMEOUT_SECONDS = 10.0

LANGUAGE_TERMS = [
    "opt out",
    "opt-out",
    "do not sell",
    "do not share",
    "your privacy choices",
    "privacy choices",
    "ccpa",
    "cpra",
    "privacy rights",
    "consumer privacy",
    "data subject",
    "delete my",
    "request to know",
    "right to know",
    "right to delete",
    "dsar",
]


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _decode(body: bytes, charset: Optional[str]) -> str:
    for enc in [charset, "utf-8", "latin-1"]:
        if not enc:
            continue
        try:
            return body.decode(enc, errors="ignore")
        except LookupError:
            continue
    return body.decode("utf-8", errors="ignore")


def extract_text_and_signals(body: bytes, content_type: str, charset: Optional[str] = None) -> tuple[str, bool, Optional[str]]:
    """Return (plain_text, language_found, snippet) from HTML, PDF, or text bytes."""
    if not body:
        return "", False, None

    content_type = (content_type or "").lower()
    text = ""
    if "pdf" in content_type or body[:5] == b"%PDF-":
        try:
            doc = pymupdf.open(stream=body, filetype="pdf")
            try:
                text = " ".join(page.get_text() for page in doc)
            finally:
                doc.close()
        except Exception:
            text = ""
    else:
        raw = _decode(body, charset)
        if "html" in content_type or "<html" in raw[:500].lower() or "<body" in raw[:500].lower():
            try:
                parser = LexborHTMLParser(raw)
                for node in parser.css("script, style, noscript, svg, template"):
                    node.decompose()
                body_node = parser.body
                text = body_node.text(separator=" ") if body_node is not None else parser.text(separator=" ")
            except Exception:
                text = raw
        else:
            text = raw

    text = _normalize_text(text)
    lower = text.lower()
    positions = [(lower.find(term), term) for term in LANGUAGE_TERMS if lower.find(term) >= 0]
    if not positions:
        snippet = text[:240] if text else None
        return text, False, snippet

    pos, _term = min(positions, key=lambda p: p[0])
    start = max(0, pos - 120)
    end = min(len(text), pos + 300)
    snippet = text[start:end].strip()[:400]
    return text, True, snippet


def is_homepage_url(url: Optional[str], website: Optional[str]) -> bool:
    if not url or not website:
        return False
    try:
        u = urlparse(url)
        w = urlparse(website)
    except Exception:
        return False
    u_host = (u.netloc or "").lower().removeprefix("www.")
    w_host = (w.netloc or "").lower().removeprefix("www.")
    u_path = (u.path or "/").rstrip("/") or "/"
    w_path = (w.path or "/").rstrip("/") or "/"
    return u_host == w_host and u_path == w_path and u_path == "/"


async def _stream_once(client: httpx.AsyncClient, url: str) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        async with client.stream("GET", url) as resp:
            chunks: list[bytes] = []
            total = 0
            async for chunk in resp.aiter_bytes():
                chunks.append(chunk)
                total += len(chunk)
                if total >= MAX_BYTES:
                    break
            return {
                "http_status": resp.status_code,
                "final_url": str(resp.url),
                "content_type": resp.headers.get("content-type", ""),
                "charset": resp.charset_encoding,
                "body": b"".join(chunks),
                "error": None,
                "elapsed_ms": int((time.perf_counter() - started) * 1000),
            }
    except Exception as exc:  # network/timeout/SSL errors are recorded, not raised
        return {
            "http_status": None,
            "final_url": None,
            "content_type": "",
            "charset": None,
            "body": b"",
            "error": f"{type(exc).__name__}: {exc}"[:300],
            "elapsed_ms": int((time.perf_counter() - started) * 1000),
        }


async def fetch_page(client: httpx.AsyncClient, url: Optional[str], semaphore: asyncio.Semaphore) -> dict[str, Any]:
    if not url:
        return {
            "http_status": None,
            "final_url": None,
            "content_type": "",
            "charset": None,
            "body": b"",
            "error": "missing_url",
            "elapsed_ms": 0,
        }
    async with semaphore:
        result = await _stream_once(client, url)
        # If HTTPS failed at the transport layer, try plain HTTP once.
        if result["error"] and url.startswith("https://"):
            fallback = await _stream_once(client, "http://" + url[len("https://") :])
            if not fallback["error"]:
                return fallback
        return result


def _check_from_fetch(
    broker: RegistryBroker,
    kind: str,
    url: Optional[str],
    fetched: dict[str, Any],
    *,
    year: int,
    checked_at: datetime,
) -> RegistryLinkCheck:
    text, language_found, snippet = extract_text_and_signals(
        fetched["body"], fetched["content_type"], fetched.get("charset")
    )
    final_url = fetched["final_url"]
    return RegistryLinkCheck(
        broker_id=broker.broker_id,
        year=year,
        kind=kind,
        url=url,
        http_status=fetched["http_status"],
        final_url=final_url,
        redirected=bool(final_url and url and final_url.rstrip("/") != url.rstrip("/")),
        content_type=(fetched["content_type"] or "")[:128] or None,
        language_found=language_found,
        is_homepage=(is_homepage_url(final_url or url, broker.website) if kind == "rights" else True),
        snippet=snippet,
        content_hash=hashlib.sha256(fetched["body"]).hexdigest() if fetched["body"] else None,
        checked_at=checked_at,
        error=fetched["error"],
    )


async def audit_broker(
    client: httpx.AsyncClient,
    broker: RegistryBroker,
    semaphore: asyncio.Semaphore,
    *,
    year: int,
    checked_at: datetime,
) -> list[RegistryLinkCheck]:
    website_url = broker.website
    rights_url = broker.rights_url

    # If the published rights URL is just the homepage, reuse the website fetch.
    reuse_for_rights = bool(rights_url and broker.rights_is_homepage)
    if reuse_for_rights:
        website_fetch = await fetch_page(client, website_url, semaphore)
        rights_fetch = website_fetch
    else:
        website_fetch, rights_fetch = await asyncio.gather(
            fetch_page(client, website_url, semaphore),
            fetch_page(client, rights_url, semaphore),
        )

    checks: list[RegistryLinkCheck] = []
    if website_url:
        checks.append(_check_from_fetch(broker, "website", website_url, website_fetch, year=year, checked_at=checked_at))
    if rights_url:
        rights_check = _check_from_fetch(broker, "rights", rights_url, rights_fetch, year=year, checked_at=checked_at)
        if reuse_for_rights:
            rights_check.is_homepage = True
        checks.append(rights_check)
    return checks


async def audit_registry(
    session: AsyncSession,
    *,
    year: int = 2026,
    limit: Optional[int] = None,
    concurrency: int = 20,
) -> dict[str, Any]:
    started = time.perf_counter()
    query = select(RegistryBroker).where(RegistryBroker.year == year).order_by(RegistryBroker.name)
    brokers = list((await session.execute(query)).scalars().all())
    if limit is not None:
        brokers = brokers[:limit]
    broker_ids = [b.broker_id for b in brokers]

    if broker_ids:
        await session.execute(
            delete(RegistryLinkCheck).where(
                RegistryLinkCheck.year == year,
                RegistryLinkCheck.broker_id.in_(broker_ids),
            )
        )

    checked_at = datetime.now(timezone.utc)
    semaphore = asyncio.Semaphore(max(1, concurrency))
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    limits = httpx.Limits(max_connections=max(2, concurrency), max_keepalive_connections=max(2, concurrency))
    timeout = httpx.Timeout(TIMEOUT_SECONDS, connect=5.0)

    async with httpx.AsyncClient(headers=headers, timeout=timeout, follow_redirects=True, limits=limits) as client:
        results = await asyncio.gather(
            *[audit_broker(client, broker, semaphore, year=year, checked_at=checked_at) for broker in brokers]
        )

    all_checks = [check for checks in results for check in checks]
    session.add_all(all_checks)
    await session.commit()

    rights_checks = [c for c in all_checks if c.kind == "rights"]
    website_checks = [c for c in all_checks if c.kind == "website"]
    return {
        "year": year,
        "audited_brokers": len(brokers),
        "checks_total": len(all_checks),
        "rights_200": sum(1 for c in rights_checks if c.http_status == 200),
        "rights_broken": sum(1 for c in rights_checks if c.http_status is not None and c.http_status != 200),
        "rights_errors": sum(1 for c in rights_checks if c.error),
        "rights_language_found": sum(1 for c in rights_checks if c.language_found),
        "website_200": sum(1 for c in website_checks if c.http_status == 200),
        "elapsed_seconds": round(time.perf_counter() - started, 2),
    }
