from __future__ import annotations

import json
import re
from typing import Any, Literal, Optional
from urllib.parse import urljoin, urlparse

import httpx
from pydantic import BaseModel, Field

from ..config import settings
from .crawler import Page
from .letters import REQUEST_LABELS, build_letter


class RouteCandidate(BaseModel):
    request_type: Literal["know", "delete", "correct", "optout"]
    route_type: Literal["email", "web_form", "toggle"]
    route_value: str
    route_label: Optional[str] = None
    evidence_quote: str
    confidence: Literal["high", "medium", "low"] = "medium"
    reason: str = ""


class LLMExtraction(BaseModel):
    candidates: list[RouteCandidate] = Field(default_factory=list)


SYSTEM_PROMPT = """You extract privacy request routes from company web pages.
Return JSON only with this exact shape:
{"candidates":[{"request_type":"know|delete|correct|optout","route_type":"email|web_form|toggle","route_value":"...","route_label":"...","evidence_quote":"...","confidence":"high|medium|low","reason":"..."}]}

Rules:
- Only include a candidate when the page explicitly connects the route to that request type.
- evidence_quote MUST be copied verbatim from the supplied page text. Do not paraphrase.
- route_value MUST appear in the supplied page text or be a link URL from that page. Do not invent emails or URLs.
- For optout, prefer a published "Do Not Sell or Share" / "Your Privacy Choices" link as route_type "toggle".
- For know/delete/correct, use route_type "email" for a published privacy email or "web_form" for a request form.
- If nothing is explicitly supported, return {"candidates":[]}.
"""


def _normalize_ws(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def _strip_code_fences(value: str) -> str:
    text = (value or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.I)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _select_pages(pages: list[Page], max_pages: int = 3) -> list[Page]:
    def score(page: Page) -> int:
        hay = f"{page.url} {page.title}".lower()
        value = 0
        if "privacy" in hay:
            value += 5
        if "privacy-policy" in hay or "privacy policy" in hay:
            value += 3
        if page.url.rstrip("/") == pages[0].url.rstrip("/"):
            value -= 1
        return value

    usable = [p for p in pages if p.text and len(p.text) > 120]
    return sorted(usable, key=score, reverse=True)[:max_pages]


def _build_prompt(pages: list[Page], request_types: list[str]) -> str:
    parts = [
        f"Requested request types: {', '.join(request_types)}",
        "Extract only routes explicitly supported for these request types.",
        "Pages:",
    ]
    for page in pages:
        parts.append(f"--- URL: {page.url}\nTITLE: {page.title[:160]}\nTEXT:\n{page.text[:12000]}")
    return "\n\n".join(parts)


async def llm_extract_candidates(pages: list[Page], request_types: list[str]) -> list[dict[str, Any]]:
    """Call Fireworks Nexus (model `auto`) for structured route candidates.

    Returns [] when no key is configured or on any error; deterministic extraction
    remains the primary path. Candidates are validated again in merge_llm_candidates.
    """
    if not settings.fireworks_api_key or not pages or not request_types:
        return []
    selected_pages = _select_pages(pages)
    if not selected_pages:
        return []

    payload = {
        "model": settings.fireworks_model_extract,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_prompt(selected_pages, request_types)},
        ],
        "temperature": 0,
        "max_tokens": 900,
    }
    headers = {
        "Authorization": f"Bearer {settings.fireworks_api_key}",
        "Content-Type": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{settings.fireworks_base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload,
            )
        if response.status_code >= 400:
            return []
        content = response.json()["choices"][0]["message"]["content"]
        content = _strip_code_fences(content)
        try:
            parsed = LLMExtraction.model_validate_json(content)
        except Exception:
            start = content.find("{")
            end = content.rfind("}")
            if start < 0 or end <= start:
                return []
            parsed = LLMExtraction.model_validate_json(content[start : end + 1])
        return [candidate.model_dump() for candidate in parsed.candidates]
    except Exception:
        return []


def _privacy_mailbox(email: str) -> bool:
    local = email.split("@", 1)[0].lower()
    tokens = ("privacy", "dpo", "legal", "dsar", "dataprotection", "data-protection", "ccpa", "cpra")
    return any(token in local for token in tokens)


def _find_page_and_quote(pages: list[Page], quote: str) -> tuple[Optional[Page], Optional[str]]:
    normalized_quote = _normalize_ws(quote).lower()
    if len(normalized_quote) < 12:
        return None, None
    for page in pages:
        lower_text = page.text.lower()
        idx = lower_text.find(normalized_quote)
        if idx >= 0:
            return page, page.text[idx : idx + len(normalized_quote)]
    return None, None


def merge_llm_candidates(
    deterministic_requests: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    pages: list[Page],
    request_types: list[str],
    jurisdiction: str,
    domain: str,
    checked_at: str,
) -> list[dict[str, Any]]:
    """Validate LLM candidates against source text and merge only into unverified requests."""
    by_type = {req["type"]: req for req in deterministic_requests}
    for raw in candidates:
        try:
            candidate = RouteCandidate.model_validate(raw)
        except Exception:
            continue
        if candidate.request_type not in request_types:
            continue
        existing = by_type.get(candidate.request_type)
        if existing is not None and existing.get("status") == "verified":
            continue

        page, exact_quote = _find_page_and_quote(pages, candidate.evidence_quote)
        if page is None or exact_quote is None:
            continue

        route_type = candidate.route_type
        route_value = candidate.route_value.strip()
        page_text_lower = page.text.lower()

        if route_type == "email":
            if not re.match(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$", route_value):
                continue
            if not _privacy_mailbox(route_value):
                continue
            if route_value.lower() not in page_text_lower and route_value.lower() not in page.emails:
                continue
        else:
            absolute = route_value
            if not absolute.startswith(("http://", "https://")):
                absolute = urljoin(page.final_url or page.url, absolute)
            parsed = urlparse(absolute)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                continue
            link_urls = {link.url for link in page.links}
            if absolute not in link_urls and absolute.lower() not in page_text_lower:
                continue
            route_value = absolute

        item: dict[str, Any] = {
            "type": candidate.request_type,
            "label": REQUEST_LABELS.get(candidate.request_type, candidate.request_type),
            "status": "verified",
            "routeType": route_type,
            "routeValue": route_value,
            "confidence": "medium",
            "evidence": [
                {
                    "sourceUrl": page.url,
                    "sourceType": "Privacy policy" if "privacy" in f"{page.url} {page.title}".lower() else "Website page",
                    "quote": exact_quote[:420],
                    "checkedAt": checked_at,
                }
            ],
            "llmAssisted": True,
        }
        if candidate.route_label:
            item["routeLabel"] = candidate.route_label[:160]
        if route_type in ("toggle", "web_form"):
            label = item["label"]
            item["steps"] = [
                f"Open {item.get('routeLabel') or 'the published link'}",
                f"Choose '{label}' or the matching privacy control",
                "Confirm and save your choice",
            ]
        if route_type in ("email", "web_form"):
            item["letter"] = build_letter(
                candidate.request_type,
                jurisdiction,
                domain,
                route_email=route_value if route_type == "email" else None,
            )
        by_type[candidate.request_type] = item

    return [by_type[t] for t in request_types if t in by_type]
