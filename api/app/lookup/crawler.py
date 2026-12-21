from __future__ import annotations

import asyncio
import re
import time
from dataclasses import dataclass, field
from typing import Any, Optional
from urllib.parse import urljoin, urlparse

import httpx
from email_validator import EmailNotValidError, validate_email
from lxml import etree
from selectolax.lexbor import LexborHTMLParser

USER_AGENT = "PrivacyRightsAutopilot/0.1 (research crawler; respectful)"
MAX_BYTES = 1_500_000
TIMEOUT_SECONDS = 5.0

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

STRONG_LINK_TERMS = [
    "privacy policy",
    "privacy notice",
    "your privacy choices",
    "do not sell",
    "do not share",
    "privacy choices",
    "data subject",
    "dsar",
    "consumer privacy",
    "ccpa",
    "cpra",
    "privacy rights",
    "opt out",
    "opt-out",
    "privacy request",
    "request form",
]

WEAK_LINK_TERMS = ["privacy", "legal", "your-privacy", "data-protection"]

COMMON_PATHS = [
    "/privacy",
    "/privacy-policy",
    "/privacy.html",
    "/legal/privacy",
    "/privacy-notice",
    "/your-privacy-choices",
    "/do-not-sell",
]

EXCLUDED_HOST_FRAGMENTS = [
    "facebook.com",
    "twitter.com",
    "x.com",
    "linkedin.com",
    "instagram.com",
    "youtube.com",
    "pinterest.com",
    "tiktok.com",
    "google.com",
    "apple.com",
]

EXCLUDED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".css", ".js", ".ico", ".woff", ".woff2", ".zip")

EMAIL_PRIORITY = ("privacy", "dpo", "dataprotection", "data-protection", "dsar", "legal", "privacyteam", "privacy.team", "ccpa")


@dataclass
class Link:
    url: str
    text: str
    score: int


@dataclass
class FormInfo:
    action: str
    method: str
    text: str


@dataclass
class Page:
    url: str
    final_url: str
    status: Optional[int]
    content_type: str
    title: str = ""
    text: str = ""
    links: list[Link] = field(default_factory=list)
    emails: list[str] = field(default_factory=list)
    forms: list[FormInfo] = field(default_factory=list)
    elapsed_ms: int = 0
    error: Optional[str] = None


def normalize_domain(value: str) -> str:
    raw = (value or "").strip().lower()
    if not raw:
        return ""
    if "://" not in raw:
        raw = "https://" + raw
    parsed = urlparse(raw)
    host = (parsed.netloc or parsed.path or "").split("/")[0].lower()
    return host.removeprefix("www.")


def base_url_for(domain: str) -> str:
    raw = (domain or "").strip()
    if not raw:
        return ""
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw.rstrip("/")
    return "https://" + raw.strip("/")


def host_key(url: str) -> str:
    try:
        return (urlparse(url).netloc or "").lower().removeprefix("www.")
    except Exception:
        return ""


def same_site(url: str, base_host: str) -> bool:
    host = host_key(url)
    return bool(host and base_host and (host == base_host or host.endswith("." + base_host)))


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def _decode(body: bytes, charset: Optional[str]) -> str:
    for enc in [charset, "utf-8", "latin-1"]:
        if not enc:
            continue
        try:
            return body.decode(enc, errors="ignore")
        except LookupError:
            continue
    return body.decode("utf-8", errors="ignore")


def _valid_email(value: str) -> Optional[str]:
    email = value.strip().strip(".,;:()[]<>\"'").lower()
    if not email or any(email.endswith(ext) for ext in EXCLUDED_EXTENSIONS):
        return None
    try:
        result = validate_email(email, check_deliverability=False)
        return result.normalized.lower()
    except EmailNotValidError:
        return None


def _sort_emails(emails: set[str]) -> list[str]:
    def key(email: str) -> tuple[int, str]:
        local = email.split("@", 1)[0]
        for index, prefix in enumerate(EMAIL_PRIORITY):
            if local == prefix or local.startswith(prefix):
                return (index, email)
        return (len(EMAIL_PRIORITY), email)

    return sorted(emails, key=key)[:10]


def score_link(text: str, href: str) -> int:
    t = (text or "").lower()
    h = (href or "").lower()
    score = 0
    for term in STRONG_LINK_TERMS:
        if term in t:
            score += 4
        if term.replace(" ", "-") in h or term.replace(" ", "") in h:
            score += 1
    for term in WEAK_LINK_TERMS:
        if term in t:
            score += 1
        if term in h:
            score += 1
    return score


def _is_candidate_url(url: str, base_host: str) -> bool:
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    if not same_site(url, base_host):
        return False
    lower = url.lower()
    if any(fragment in lower for fragment in EXCLUDED_HOST_FRAGMENTS):
        return False
    if any(lower.split("?")[0].endswith(ext) for ext in EXCLUDED_EXTENSIONS):
        return False
    return True


def parse_page(
    url: str,
    *,
    final_url: Optional[str] = None,
    status: Optional[int] = None,
    content_type: str = "",
    body: bytes = b"",
    charset: Optional[str] = None,
    elapsed_ms: int = 0,
    error: Optional[str] = None,
) -> Page:
    final = final_url or url
    base_host = host_key(final) or host_key(url)
    if error or not body:
        return Page(
            url=url,
            final_url=final,
            status=status,
            content_type=content_type,
            elapsed_ms=elapsed_ms,
            error=error or "empty_response",
        )

    content_type_lower = (content_type or "").lower()
    raw = _decode(body, charset)
    page = Page(url=url, final_url=final, status=status, content_type=content_type, elapsed_ms=elapsed_ms)

    if "html" in content_type_lower or "<html" in raw[:600].lower() or "<body" in raw[:600].lower():
        try:
            parser = LexborHTMLParser(raw)
            title_node = parser.css_first("title")
            page.title = _normalize_text(title_node.text()) if title_node is not None else ""
            for node in parser.css("script, style, noscript, svg, template"):
                node.decompose()
            body_node = parser.body
            page.text = _normalize_text(body_node.text(separator=" ") if body_node is not None else parser.text(separator=" "))

            links: dict[str, Link] = {}
            for anchor in parser.css("a[href]"):
                href = (anchor.attributes.get("href") or "").strip()
                if not href:
                    continue
                if href.lower().startswith("mailto:"):
                    continue
                if href.startswith("#") or href.lower().startswith(("javascript:", "tel:")):
                    continue
                absolute = urljoin(final, href)
                if not _is_candidate_url(absolute, base_host):
                    continue
                anchor_text = _normalize_text(anchor.text())
                score = score_link(anchor_text, absolute)
                if score <= 0:
                    continue
                existing = links.get(absolute)
                if existing is None or score > existing.score:
                    links[absolute] = Link(url=absolute, text=anchor_text, score=score)
            page.links = sorted(links.values(), key=lambda l: (-l.score, l.url))

            for form in parser.css("form"):
                action = (form.attributes.get("action") or "").strip()
                if not action:
                    continue
                absolute_action = urljoin(final, action)
                if not _is_candidate_url(absolute_action, base_host):
                    continue
                page.forms.append(
                    FormInfo(
                        action=absolute_action,
                        method=(form.attributes.get("method") or "get").lower(),
                        text=_normalize_text(form.text())[:300],
                    )
                )
        except Exception as exc:  # malformed HTML should not kill the lookup
            page.error = f"parse_error: {type(exc).__name__}"
            page.text = _normalize_text(raw)[:50_000]
    else:
        page.text = _normalize_text(raw)

    emails: set[str] = set()
    for match in EMAIL_RE.findall(page.text):
        valid = _valid_email(match)
        if valid:
            emails.add(valid)
    # mailto addresses are extracted separately so plain-text emails and
    # mailto links share the same validation/filtering path.
    try:
        parser_for_mailto = LexborHTMLParser(raw) if ("html" in content_type_lower or "<html" in raw[:600].lower()) else None
        if parser_for_mailto is not None:
            for anchor in parser_for_mailto.css("a[href]"):
                href = (anchor.attributes.get("href") or "").strip()
                if href.lower().startswith("mailto:"):
                    valid = _valid_email(href.split(":", 1)[1].split("?", 1)[0])
                    if valid:
                        emails.add(valid)
    except Exception:
        pass
    page.emails = _sort_emails(emails)
    return page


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
    except Exception as exc:
        return {
            "http_status": None,
            "final_url": None,
            "content_type": "",
            "charset": None,
            "body": b"",
            "error": f"{type(exc).__name__}: {exc}"[:300],
            "elapsed_ms": int((time.perf_counter() - started) * 1000),
        }


async def fetch_raw(client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore) -> dict[str, Any]:
    async with semaphore:
        try:
            result = await asyncio.wait_for(_stream_once(client, url), timeout=TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            result = {
                "http_status": None,
                "final_url": None,
                "content_type": "",
                "charset": None,
                "body": b"",
                "error": f"TimeoutError: total request timeout ({TIMEOUT_SECONDS}s)",
                "elapsed_ms": int(TIMEOUT_SECONDS * 1000),
            }
        error_lower = (result.get("error") or "").lower()
        is_timeout = "timeout" in error_lower or "timed out" in error_lower
        # Plain HTTP fallback only for quick transport/TLS failures, not slow timeouts.
        if result["error"] and url.startswith("https://") and not is_timeout:
            try:
                fallback = await asyncio.wait_for(
                    _stream_once(client, "http://" + url[len("https://") :]), timeout=TIMEOUT_SECONDS
                )
            except asyncio.TimeoutError:
                fallback = None
            if fallback and not fallback["error"]:
                return fallback
        return result


async def fetch_page(client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore) -> Page:
    fetched = await fetch_raw(client, url, semaphore)
    return parse_page(
        url,
        final_url=fetched["final_url"],
        status=fetched["http_status"],
        content_type=fetched["content_type"],
        body=fetched["body"],
        charset=fetched["charset"],
        elapsed_ms=fetched["elapsed_ms"],
        error=fetched["error"],
    )


async def fetch_sitemap_candidates(client: httpx.AsyncClient, base: str, semaphore: asyncio.Semaphore) -> tuple[list[str], str]:
    sitemap_url = base.rstrip("/") + "/sitemap.xml"
    fetched = await fetch_raw(client, sitemap_url, semaphore)
    if fetched["error"] or not fetched["body"]:
        return [], "no sitemap found"
    try:
        root = etree.fromstring(fetched["body"])
    except Exception:
        return [], "sitemap not XML"
    locs = [el.text.strip() for el in root.iter() if el.tag.endswith("loc") and el.text]
    candidates = [
        loc
        for loc in locs
        if any(term in loc.lower() for term in ["privacy", "do-not-sell", "do-not-share", "privacy-choices", "dsar", "ccpa", "opt-out"])
    ]
    return candidates[:6], f"{len(locs)} URLs, {len(candidates)} privacy matches"


SECOND_HOP_LIMIT = 4
SECOND_HOP_MIN_SCORE = 4


def second_hop_candidates(pages: list[Page], seen: set[str], *, limit: int = SECOND_HOP_LIMIT) -> list[str]:
    """Pick high-signal privacy links from already-fetched pages.

    Many sites bury their actual notices and choices pages one level below a
    "Privacy & Other Policies" hub. Follow those links (bounded, no PDFs)
    without crawling the whole site. Mutates ``seen`` to avoid re-fetching.
    """
    urls: list[str] = []
    for page in pages[1:]:
        for link in page.links:
            if link.score < SECOND_HOP_MIN_SCORE:
                continue
            key = link.url.rstrip("/")
            if key in seen:
                continue
            if link.url.lower().split("?")[0].endswith(".pdf"):
                continue
            seen.add(key)
            urls.append(link.url)
            if len(urls) >= limit:
                return urls
    return urls


async def discover_pages(client: httpx.AsyncClient, domain: str, *, max_pages: int = 6, concurrency: int = 7) -> dict[str, Any]:
    base = base_url_for(domain)
    base_host = host_key(base)
    semaphore = asyncio.Semaphore(max(1, concurrency))

    home = await fetch_page(client, base, semaphore)
    if home.error:
        sitemap_candidates, sitemap_detail = [], "skipped (homepage failed)"
    else:
        try:
            sitemap_candidates, sitemap_detail = await asyncio.wait_for(
                fetch_sitemap_candidates(client, base, semaphore), timeout=3.0
            )
        except asyncio.TimeoutError:
            sitemap_candidates, sitemap_detail = [], "sitemap timed out"

    candidate_urls: list[str] = []
    seen = {home.final_url.rstrip("/"), base.rstrip("/")}
    if home.error:
        # Homepage failed: try a few common privacy paths in one wave.
        for path in COMMON_PATHS[:3]:
            url = base.rstrip("/") + path
            seen.add(url.rstrip("/"))
            candidate_urls.append(url)
    else:
        candidate_limit = max_pages + 1
        for link in home.links:
            url = link.url.rstrip("/")
            if url in seen:
                continue
            seen.add(url)
            candidate_urls.append(link.url)
            if len(candidate_urls) >= candidate_limit:
                break
        for path in COMMON_PATHS:
            url = base.rstrip("/") + path
            if url.rstrip("/") in seen:
                continue
            if len(candidate_urls) >= candidate_limit:
                break
            seen.add(url.rstrip("/"))
            candidate_urls.append(url)
        for url in sitemap_candidates:
            if url.rstrip("/") in seen:
                continue
            if len(candidate_urls) >= candidate_limit:
                break
            seen.add(url.rstrip("/"))
            candidate_urls.append(url)

    fetched = await asyncio.gather(*[fetch_page(client, url, semaphore) for url in candidate_urls]) if candidate_urls else []
    pages: list[Page] = [home]
    for page in fetched:
        if page.error and page.status is None:
            continue
        if page.status is not None and page.status >= 400:
            continue
        if not page.text:
            continue
        pages.append(page)

    # Second hop: follow privacy notices and choices pages linked from the
    # pages we already fetched (for example, a "Privacy & Other Policies" hub).
    second_hop_urls = second_hop_candidates(pages, seen)
    if second_hop_urls:
        more = await asyncio.gather(*[fetch_page(client, url, semaphore) for url in second_hop_urls])
        for page in more:
            if page.error and page.status is None:
                continue
            if page.status is not None and page.status >= 400:
                continue
            if not page.text:
                continue
            pages.append(page)

    return {
        "home": home,
        "pages": pages,
        "sitemap_detail": sitemap_detail,
        "links_found": len(home.links),
    }
