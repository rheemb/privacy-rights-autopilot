from __future__ import annotations

from typing import Any, Optional

from .crawler import Link, Page
from .letters import REQUEST_LABELS, build_letter

REQUEST_TERMS: dict[str, list[str]] = {
    "know": [
        "request to know",
        "right to know",
        "request access",
        "request to access",
        "right to access",
        "access your personal information",
        "access your data",
        "request a copy",
        "request a copy of your",
        "right of access",
        "data subject access request",
        "dsar",
        "what personal information",
        "know what personal information",
        "right to request access",
        "right to request a copy",
        "right to request information",
        "right to request the following",
    ],
    "delete": [
        "request to delete",
        "right to delete",
        "delete your personal information",
        "delete personal information",
        "deletion request",
        "delete my personal information",
        "request deletion",
        "request that we delete",
        "erase your personal information",
        "erase personal information",
    ],
    "correct": [
        "request to correct",
        "right to correct",
        "correct your personal information",
        "correct inaccurate",
        "update inaccurate",
        "rectify",
        "rectification",
        "update your personal information",
    ],
    "optout": [
        "do not sell",
        "do not share",
        "opt out of the sale",
        "opt-out of the sale",
        "opt out of sale",
        "opt-out of sale",
        "opt out of sharing",
        "opt-out of sharing",
        "your privacy choices",
        "privacy choices",
    ],
}

GENERIC_PRIVACY_TERMS = [
    "privacy request",
    "privacy requests",
    "privacy inquiry",
    "privacy inquiries",
    "contact our privacy",
    "privacy team",
    "data protection officer",
]

OPTOUT_LINK_TERMS = [
    "do not sell",
    "do not share",
    "your privacy choices",
    "privacy choices",
    "opt out",
    "opt-out",
    "opt out of sale",
    "opt out of sharing",
]

FORM_LINK_TERMS = [
    "request form",
    "submit a request",
    "privacy request",
    "data subject request",
    "dsar",
    "privacy-request",
    "data-request",
    "request/",
    "consumer request",
]


def find_sentence(text: str, terms: list[str]) -> Optional[str]:
    if not text:
        return None
    lower = text.lower()
    best_pos: Optional[int] = None
    for term in terms:
        pos = lower.find(term)
        if pos >= 0 and (best_pos is None or pos < best_pos):
            best_pos = pos
    if best_pos is None:
        return None
    start = text.rfind(". ", 0, best_pos)
    if start == -1 or best_pos - start > 220:
        start = max(0, best_pos - 160)
    else:
        start += 2
    end = text.find(". ", best_pos)
    if end == -1 or end - best_pos > 320:
        end = min(len(text), best_pos + 280)
    else:
        end += 1
    return text[start:end].strip()[:420]


def _privacy_mailbox(email: str) -> bool:
    local = email.split("@", 1)[0].lower()
    tokens = ("privacy", "dpo", "legal", "dsar", "dataprotection", "data-protection", "ccpa", "cpra")
    return any(token in local for token in tokens)


def _page_source_type(page: Page) -> str:
    url_title = f"{page.url} {page.title}".lower()
    if "privacy" in url_title:
        return "Privacy policy"
    if "choice" in url_title or "do-not-sell" in url_title:
        return "Privacy choices page"
    return "Website page"


def pick_privacy_page(pages: list[Page]) -> Page:
    def score(page: Page) -> int:
        hay = f"{page.url} {page.title}".lower()
        value = 0
        if "privacy-policy" in hay or "privacy policy" in hay:
            value += 5
        if "privacy" in hay:
            value += 3
        if "privacy" in page.url.lower():
            value += 2
        if page.url.rstrip("/") == pages[0].url.rstrip("/"):
            value -= 1
        return value

    return max(pages, key=score)


def find_explicit(pages: list[Page], terms: list[str]) -> tuple[Optional[Page], Optional[str]]:
    # Prefer non-home privacy pages first, then the rest.
    ordered = sorted(pages, key=lambda p: (p.url.rstrip("/") == pages[0].url.rstrip("/"), -len(p.url)))
    for page in ordered:
        sentence = find_sentence(page.text, terms)
        if sentence:
            return page, sentence
    return None, None


def pick_email(pages: list[Page]) -> tuple[Optional[str], Optional[Page]]:
    # Prefer a privacy-oriented mailbox anywhere on the site before falling
    # back to the first available address.
    for page in pages:
        for email in page.emails:
            if _privacy_mailbox(email):
                return email, page
    for page in pages:
        if page.emails:
            return page.emails[0], page
    return None, None


def find_optout_link(pages: list[Page]) -> Optional[tuple[Page, Link]]:
    best: Optional[tuple[int, Page, Link]] = None
    for page in pages:
        for link in page.links:
            hay = f"{link.text} {link.url}".lower()
            if not any(term in hay for term in OPTOUT_LINK_TERMS):
                continue
            score = link.score
            text = link.text.lower()
            if "your privacy choices" in text or "do not sell" in text or "do not share" in text:
                score += 5
            if "opt out" in text or "opt-out" in text:
                score += 2
            if best is None or score > best[0]:
                best = (score, page, link)
    if best is None:
        return None
    return best[1], best[2]


def find_request_form(pages: list[Page]) -> Optional[tuple[Page, str, str]]:
    # Prefer explicit form actions, then links whose text/href indicates a request form.
    for page in pages:
        for form in page.forms:
            hay = f"{form.action} {form.text}".lower()
            if any(term in hay for term in ["privacy", "dsar", "data-request", "request", "opt-out", "do-not-sell"]):
                label = form.text[:80] if form.text else "Privacy request form"
                return page, form.action, label
    for page in pages:
        for link in page.links:
            hay = f"{link.text} {link.url}".lower()
            if any(term in hay for term in FORM_LINK_TERMS):
                return page, link.url, (link.text or "Privacy request form")
    return None


def _evidence(page: Page, quote: str, checked_at: str) -> dict[str, str]:
    return {
        "sourceUrl": page.url,
        "sourceType": _page_source_type(page),
        "quote": quote[:420],
        "checkedAt": checked_at,
    }


def _unverified(label: str, request_type: str, privacy_page_url: str) -> dict[str, Any]:
    return {
        "type": request_type,
        "label": label,
        "status": "unverified",
        "routeType": "none",
        "confidence": "low",
        "evidence": [],
        "officialPrivacyPage": privacy_page_url,
    }


def extract_requests(
    pages: list[Page],
    domain: str,
    request_types: list[str],
    jurisdiction: str,
    checked_at: str,
) -> list[dict[str, Any]]:
    privacy_page = pick_privacy_page(pages)
    privacy_url = privacy_page.url
    email, email_page = pick_email(pages)
    optout_link = find_optout_link(pages)
    form_info = find_request_form(pages)

    results: list[dict[str, Any]] = []
    for request_type in request_types:
        label = REQUEST_LABELS.get(request_type, request_type)
        explicit_page, explicit_quote = find_explicit(pages, REQUEST_TERMS.get(request_type, []))

        # Opt-out: prefer a published choices/do-not-sell link.
        if request_type == "optout" and optout_link is not None:
            link_page, link = optout_link
            quote = link.text or explicit_quote or "Your Privacy Choices"
            results.append(
                {
                    "type": "optout",
                    "label": label,
                    "status": "verified",
                    "routeType": "toggle",
                    "routeLabel": link.text or "Your Privacy Choices",
                    "routeValue": link.url,
                    "confidence": "high",
                    "evidence": [_evidence(link_page, quote, checked_at)],
                    "steps": [
                        f"Open {link.text or 'Your Privacy Choices'}",
                        "Choose 'Do Not Sell or Share My Personal Information' or toggle the opt-out control",
                        "Confirm and save your choice",
                    ],
                }
            )
            continue

        # Requests with an explicit published instruction.
        if explicit_page is not None and explicit_quote:
            route_type: Optional[str] = None
            route_value: Optional[str] = None
            route_label: Optional[str] = None
            steps: Optional[list[str]] = None
            confidence = "high"

            email_is_privacy = bool(email) and (_privacy_mailbox(email) or email.lower() in explicit_quote.lower())

            if request_type == "know":
                if email and email_is_privacy:
                    route_type, route_value = "email", email
                    if email_page and email_page.url != explicit_page.url:
                        confidence = "medium"
                elif form_info:
                    form_page, form_url, form_label = form_info
                    route_type, route_value, route_label = "web_form", form_url, form_label
                    confidence = "high" if form_page.url == explicit_page.url else "medium"
            else:
                if form_info:
                    form_page, form_url, form_label = form_info
                    route_type, route_value, route_label = "web_form", form_url, form_label
                    confidence = "high" if form_page.url == explicit_page.url else "medium"
                elif email and email_is_privacy:
                    route_type, route_value = "email", email
                    if email_page and email_page.url != explicit_page.url:
                        confidence = "medium"

            if route_type and route_value:
                if route_type == "web_form":
                    steps = [
                        "Open the request form",
                        f"Choose '{label}'",
                        "Fill in your details and submit",
                    ]
                letter = build_letter(
                    request_type,
                    jurisdiction,
                    domain,
                    route_email=route_value if route_type == "email" else None,
                )
                item: dict[str, Any] = {
                    "type": request_type,
                    "label": label,
                    "status": "verified",
                    "routeType": route_type,
                    "routeValue": route_value,
                    "confidence": confidence,
                    "evidence": [_evidence(explicit_page, explicit_quote, checked_at)],
                    "letter": letter,
                }
                if route_label:
                    item["routeLabel"] = route_label
                if steps:
                    item["steps"] = steps
                results.append(item)
                continue

        # Generic privacy-request fallback: a published privacy request channel
        # plus a sentence about privacy requests. Kept at medium confidence.
        # Require a privacy-oriented mailbox (privacy@, dpo@, legal@, …) so we
        # do not recommend a press@ or unrelated inbox for a privacy request.
        generic_page, generic_quote = find_explicit(pages, GENERIC_PRIVACY_TERMS)
        privacy_mailbox = bool(email) and _privacy_mailbox(email)
        if generic_page and generic_quote:
            if request_type == "know" and email and privacy_mailbox:
                results.append(
                    {
                        "type": "know",
                        "label": label,
                        "status": "verified",
                        "routeType": "email",
                        "routeValue": email,
                        "confidence": "medium",
                        "evidence": [_evidence(generic_page, generic_quote, checked_at)],
                        "letter": build_letter("know", jurisdiction, domain, route_email=email),
                    }
                )
                continue
            if request_type in ("know", "delete", "correct") and form_info:
                form_page, form_url, form_label = form_info
                results.append(
                    {
                        "type": request_type,
                        "label": label,
                        "status": "verified",
                        "routeType": "web_form",
                        "routeValue": form_url,
                        "routeLabel": form_label,
                        "confidence": "medium",
                        "evidence": [_evidence(generic_page, generic_quote, checked_at)],
                        "letter": build_letter(request_type, jurisdiction, domain),
                        "steps": ["Open the request form", f"Choose '{label}'", "Fill in your details and submit"],
                    }
                )
                continue

        results.append(_unverified(label, request_type, privacy_url))
    return results


NEGATIVE_SALE_TERMS = [
    "we do not sell",
    "we don't sell",
    "we do not share",
    "we don't share",
    "does not sell",
    "does not share",
    "we never sell",
    "we never share",
]


def apply_conflicts(
    requests: list[dict[str, Any]],
    pages: list[Page],
    registry: Optional[dict[str, Any]],
    checked_at: str,
) -> list[dict[str, Any]]:
    """Flag a genuine company-vs-registry disagreement for opt-out.

    Only triggers when the company page makes a negative sale/share claim while
    the CPPA registry filing reports sold/shared recipients. Separate valid
    options are not treated as a conflict.
    """
    if not registry or not registry.get("registered"):
        return requests
    sold_to = registry.get("soldTo") or []
    if not sold_to:
        return requests
    page, quote = find_explicit(pages, NEGATIVE_SALE_TERMS)
    if page is None or not quote:
        return requests
    privacy_url = pick_privacy_page(pages).url
    for request in requests:
        if request.get("type") == "optout" and request.get("status") == "verified":
            request["status"] = "conflict"
            request["routeType"] = "none"
            request["confidence"] = "low"
            for key in ("routeValue", "routeLabel", "steps", "letter"):
                request.pop(key, None)
            request["evidence"] = [_evidence(page, quote, checked_at)]
            request["officialPrivacyPage"] = privacy_url
            request["conflictNote"] = (
                "The company page states it does not sell or share personal information, while the CPPA registry "
                f"filing reports sold/shared to: {', '.join(sold_to)}. Showing the official privacy page only; no draft is shown."
            )
    return requests


def merge_saved_requests(
    live_requests: list[dict[str, Any]],
    previous_result: dict[str, Any],
) -> tuple[list[dict[str, Any]], bool]:
    """For each unverified live request, fall back to a verified saved request."""
    previous_requests = {
        item.get("type"): item
        for item in previous_result.get("requests", [])
        if isinstance(item, dict)
    }
    previous_checked = previous_result.get("checkedAt") or "an earlier date"
    merged: list[dict[str, Any]] = []
    saved_any = False
    for request in live_requests:
        previous = previous_requests.get(request.get("type"))
        if request.get("status") == "unverified" and previous and previous.get("status") == "verified":
            saved = dict(previous)
            saved["saved"] = True
            saved["savedCheckedAt"] = previous_checked
            merged.append(saved)
            saved_any = True
        else:
            merged.append(request)
    return merged, saved_any
