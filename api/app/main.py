from __future__ import annotations

import json
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .db import get_session, init_db
from .deadlines.calculator import compute_deadlines
from .export_pdf import build_lookup_pdf
from .lookup.crawler import normalize_domain
from .lookup.orchestrator import run_lookup, stream_lookup
from .models import Lookup, RegistryBroker, RegistryLinkCheck, RegistryMetric, RequestRecord
from .registry.score import score_publishing_health
from .requests.escalation import build_escalation
from .requests.service import request_to_dict


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Privacy Rights Autopilot API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CATEGORY_FIELDS: dict[str, tuple[str, str]] = {
    "minors": ("collects_minors", "Minors' data"),
    "logins": ("collects_logins", "Account logins"),
    "gov_id": ("collects_gov_id", "Government IDs"),
    "citizenship": ("collects_citizenship", "Citizenship"),
    "union": ("collects_union", "Union membership"),
    "sexual_orientation": ("collects_sexual_orientation", "Sexual orientation"),
    "gender_identity": ("collects_gender_identity", "Gender identity"),
    "biometric": ("collects_biometric", "Biometric data"),
    "geolocation": ("collects_geolocation", "Precise geolocation"),
    "reproductive_health": ("collects_reproductive_health", "Reproductive health"),
}

SOLD_FIELDS: dict[str, tuple[str, str]] = {
    "foreign_actor": ("sold_foreign_actor", "Foreign actor"),
    "federal_gov": ("sold_federal_gov", "Federal government"),
    "state_govs": ("sold_state_govs", "State governments"),
    "law_enforcement": ("sold_law_enforcement", "Law enforcement"),
    "genai": ("sold_genai", "GenAI developer"),
}

REG_FIELDS: dict[str, tuple[str, str]] = {
    "fcra": ("regulated_fcra", "FCRA"),
    "glba": ("regulated_glba", "GLBA"),
    "iippa": ("regulated_iippa", "IIPPA"),
    "cmia": ("regulated_cmia", "CMIA"),
    "hipaa": ("regulated_hipaa", "HIPAA"),
}


def _labels(broker: RegistryBroker, mapping: dict[str, tuple[str, str]]) -> list[str]:
    return [label for field, label in mapping.values() if getattr(broker, field)]


def _latest_checks(checks: list[RegistryLinkCheck]) -> dict[tuple[str, str], RegistryLinkCheck]:
    latest: dict[tuple[str, str], RegistryLinkCheck] = {}
    for check in sorted(checks, key=lambda c: c.checked_at, reverse=True):
        latest.setdefault((check.broker_id, check.kind), check)
    return latest


def _health(broker: RegistryBroker, rights: Optional[RegistryLinkCheck], website: Optional[RegistryLinkCheck]):
    if rights is None and website is None:
        return None
    score = score_publishing_health(
        rights_status=rights.http_status if rights else None,
        rights_language_found=bool(rights and rights.language_found),
        email=broker.email,
        email_domain_matches=bool(broker.email and broker.website_domain and not broker.email_domain_mismatch),
        website_status=website.http_status if website else None,
        rights_is_homepage=broker.rights_is_homepage,
    )
    return score.as_dict()


def _serialize(
    broker: RegistryBroker,
    metric: Optional[RegistryMetric],
    rights: Optional[RegistryLinkCheck],
    website: Optional[RegistryLinkCheck],
    *,
    detail: bool = False,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "broker_id": broker.broker_id,
        "year": broker.year,
        "name": broker.name,
        "dba": broker.dba,
        "website": broker.website,
        "website_domain": broker.website_domain,
        "email": broker.email,
        "phone": broker.phone,
        "city": broker.city,
        "state": broker.state,
        "country": broker.country,
        "rights_url": broker.rights_url,
        "rights_url_bare": broker.rights_url_bare,
        "rights_is_homepage": broker.rights_is_homepage,
        "email_domain_mismatch": broker.email_domain_mismatch,
        "categories": _labels(broker, CATEGORY_FIELDS),
        "sold_to": _labels(broker, SOLD_FIELDS),
        "regulated": _labels(broker, REG_FIELDS),
        "drop_covered": True,
        "metrics": {
            "delete_total": metric.delete_total if metric else None,
            "delete_whole": metric.delete_whole if metric else None,
            "delete_denied": metric.delete_denied if metric else None,
            "delete_median_days": metric.delete_median_days if metric else None,
            "optout_total": metric.optout_total if metric else None,
            "fulfillment_rate": metric.fulfillment_rate if metric else None,
            "denial_rate": metric.denial_rate if metric else None,
        },
        "rights_status": rights.http_status if rights else None,
        "website_status": website.http_status if website else None,
        "checked_at": rights.checked_at.isoformat() if rights and rights.checked_at else None,
        "publishing_health": _health(broker, rights, website),
    }
    if detail:
        item.update(
            {
                "address": broker.address,
                "zip_code": broker.zip_code,
                "rights_domain": broker.rights_domain,
                "source_url": broker.source_url,
                "retrieved_at": broker.retrieved_at.isoformat() if broker.retrieved_at else None,
                "metrics_json": metric.metrics_json if metric else None,
                "checks": [
                    {
                        "kind": c.kind,
                        "url": c.url,
                        "http_status": c.http_status,
                        "final_url": c.final_url,
                        "redirected": c.redirected,
                        "content_type": c.content_type,
                        "language_found": c.language_found,
                        "is_homepage": c.is_homepage,
                        "snippet": c.snippet,
                        "content_hash": c.content_hash,
                        "checked_at": c.checked_at.isoformat() if c.checked_at else None,
                        "error": c.error,
                    }
                    for c in ([website, rights] if website or rights else [])
                    if c is not None
                ],
            }
        )
    return item


async def _load(session: AsyncSession, year: int):
    brokers = (
        (await session.execute(select(RegistryBroker).where(RegistryBroker.year == year))).scalars().all()
    )
    metrics = {
        m.broker_id: m
        for m in (
            (await session.execute(select(RegistryMetric).where(RegistryMetric.year == year))).scalars().all()
        )
    }
    checks = (
        (
            await session.execute(
                select(RegistryLinkCheck).where(RegistryLinkCheck.year == year).order_by(RegistryLinkCheck.checked_at.desc())
            )
        )
        .scalars()
        .all()
    )
    return brokers, metrics, _latest_checks(list(checks))


class LookupRequest(BaseModel):
    domain: str = Field(min_length=1, max_length=255)
    requests: list[str] = Field(default_factory=lambda: ["know", "optout"])
    jurisdiction: str = "CA"


class TrackRequestIn(BaseModel):
    lookup_id: Optional[str] = None
    company: str = Field(min_length=1, max_length=255)
    request_type: str = "know"
    jurisdiction: str = "CA"
    sent_at: Optional[datetime] = None


class RequestUpdateIn(BaseModel):
    notes: Optional[str] = None
    status: Optional[str] = None


class ReplyIn(BaseModel):
    notes: Optional[str] = None


@app.get("/api/health")
@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/lookup")
async def create_lookup(payload: LookupRequest, session: AsyncSession = Depends(get_session)) -> dict[str, Any]:
    try:
        return await run_lookup(session, payload.domain, payload.requests, payload.jurisdiction)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/lookup/stream")
async def lookup_stream(
    domain: str = Query(min_length=1, max_length=255),
    requests: str = Query(default="know,optout"),
    jurisdiction: str = Query(default="CA"),
) -> StreamingResponse:
    selected = [item.strip() for item in requests.split(",") if item.strip()]

    async def event_generator():
        async for event in stream_lookup(domain, selected, jurisdiction):
            yield f"event: {event['type']}\ndata: {json.dumps(event['data'])}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/lookup/saved")
async def get_saved_lookup(
    domain: str = Query(min_length=1, max_length=255),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    normalized = normalize_domain(domain)
    lookups = (
        await session.execute(
            select(Lookup).where(Lookup.domain == normalized).order_by(Lookup.created_at.desc())
        )
    ).scalars().all()
    for lookup in lookups:
        if lookup.result:
            return {**lookup.result, "saved": True}
    raise HTTPException(status_code=404, detail="No saved lookup for this domain")


@app.get("/api/lookup/{lookup_id}/export.pdf")
async def export_lookup_pdf(lookup_id: str, session: AsyncSession = Depends(get_session)) -> Response:
    lookup = await session.get(Lookup, lookup_id)
    if lookup is None or lookup.result is None:
        raise HTTPException(status_code=404, detail="Lookup not found")
    pdf_bytes = build_lookup_pdf(lookup.result)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="privacy-rights-autopilot-{lookup_id[:8]}.pdf"'},
    )


@app.get("/api/lookup/{lookup_id}")
async def get_lookup(lookup_id: str, session: AsyncSession = Depends(get_session)) -> dict[str, Any]:
    lookup = await session.get(Lookup, lookup_id)
    if lookup is None or lookup.result is None:
        raise HTTPException(status_code=404, detail="Lookup not found")
    return lookup.result


def require_session_id(x_session_id: Optional[str] = Header(default=None, alias="X-Session-Id")) -> str:
    value = (x_session_id or "").strip()
    if not value or len(value) > 64:
        raise HTTPException(status_code=400, detail="X-Session-Id header is required")
    return value


@app.post("/api/requests")
async def create_tracked_request(
    payload: TrackRequestIn,
    session: AsyncSession = Depends(get_session),
    session_id: str = Depends(require_session_id),
) -> dict[str, Any]:
    request_type = payload.request_type.strip().lower()
    if request_type not in {"know", "delete", "correct", "optout"}:
        raise HTTPException(status_code=400, detail="request_type must be know, delete, correct, or optout")
    jurisdiction = payload.jurisdiction.strip().upper()
    if jurisdiction not in {"CA", "EU"}:
        raise HTTPException(status_code=400, detail="jurisdiction must be CA or EU")
    sent_at = payload.sent_at or datetime.now(timezone.utc)
    if sent_at.tzinfo is None:
        sent_at = sent_at.replace(tzinfo=timezone.utc)
    deadlines = compute_deadlines(sent_at, request_type, jurisdiction)
    record = RequestRecord(
        lookup_id=payload.lookup_id,
        session_id=session_id,
        company=payload.company.strip(),
        request_type=request_type,
        jurisdiction=jurisdiction,
        sent_at=sent_at,
        status="sent",
        notes="",
        ack_due_at=deadlines["ack_due_at"],
        response_due_at=deadlines["response_due_at"],
        optout_due_at=deadlines["optout_due_at"],
        extension_due_at=deadlines["extension_due_at"],
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return request_to_dict(record)


@app.get("/api/requests")
async def list_tracked_requests(
    session: AsyncSession = Depends(get_session),
    session_id: str = Depends(require_session_id),
) -> dict[str, Any]:
    records = (
        await session.execute(
            select(RequestRecord)
            .where(RequestRecord.session_id == session_id)
            .order_by(RequestRecord.sent_at.desc(), RequestRecord.id.desc())
        )
    ).scalars().all()
    return {"items": [request_to_dict(record) for record in records]}


@app.patch("/api/requests/{request_id}")
async def update_tracked_request(
    request_id: int,
    payload: RequestUpdateIn,
    session: AsyncSession = Depends(get_session),
    session_id: str = Depends(require_session_id),
) -> dict[str, Any]:
    record = await session.get(RequestRecord, request_id)
    if record is None or record.session_id != session_id:
        raise HTTPException(status_code=404, detail="Request not found")
    if payload.notes is not None:
        record.notes = payload.notes
    if payload.status is not None:
        status = payload.status.strip().lower()
        if status not in {"sent", "replied", "closed"}:
            raise HTTPException(status_code=400, detail="status must be sent, replied, or closed")
        record.status = status
    await session.commit()
    await session.refresh(record)
    return request_to_dict(record)


@app.post("/api/requests/{request_id}/reply")
async def log_request_reply(
    request_id: int,
    payload: ReplyIn,
    session: AsyncSession = Depends(get_session),
    session_id: str = Depends(require_session_id),
) -> dict[str, Any]:
    record = await session.get(RequestRecord, request_id)
    if record is None or record.session_id != session_id:
        raise HTTPException(status_code=404, detail="Request not found")
    if payload.notes is not None:
        record.notes = payload.notes
    record.status = "replied"
    await session.commit()
    await session.refresh(record)
    return request_to_dict(record)


@app.get("/api/requests/{request_id}/escalation")
async def get_request_escalation(
    request_id: int,
    session: AsyncSession = Depends(get_session),
    session_id: str = Depends(require_session_id),
) -> dict[str, str]:
    record = await session.get(RequestRecord, request_id)
    if record is None or record.session_id != session_id:
        raise HTTPException(status_code=404, detail="Request not found")
    return {"body": build_escalation(record)}


@app.get("/api/registry/summary")
async def registry_summary(
    year: int = Query(default=settings.registry_year),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    brokers, metrics, checks = await _load(session, year)
    metric_values = list(metrics.values())
    audited = {bid for (bid, kind) in checks if kind == "rights"}
    broken = [
        c
        for (bid, kind), c in checks.items()
        if kind == "rights" and c.http_status is not None and c.http_status != 200
    ]
    last_audit = max((c.checked_at for c in checks.values() if c.checked_at), default=None)
    return {
        "year": year,
        "total_brokers": len(brokers),
        "rights_urls_homepage": sum(1 for b in brokers if b.rights_is_homepage),
        "rights_urls_bare": sum(1 for b in brokers if b.rights_url_bare),
        "email_domain_mismatch": sum(1 for b in brokers if b.email_domain_mismatch),
        "high_denial_brokers": sum(
            1
            for m in metric_values
            if m.delete_total is not None
            and m.delete_total >= 50
            and m.denial_rate is not None
            and m.denial_rate > 0.5
        ),
        "slow_response_brokers": sum(
            1 for m in metric_values if m.delete_median_days is not None and m.delete_median_days > 45
        ),
        "delete_requests_total": int(sum(m.delete_total or 0 for m in metric_values)),
        "optout_requests_total": int(sum(m.optout_total or 0 for m in metric_values)),
        "audited_brokers": len(audited),
        "broken_rights_links": len(broken),
        "last_audit_at": last_audit.isoformat() if last_audit else None,
    }


@app.get("/api/registry")
async def registry_list(
    q: str = "",
    category: str = "",
    sold_to: str = "",
    status: str = "",
    year: int = Query(default=settings.registry_year),
    limit: int = Query(default=100, ge=1, le=625),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    brokers, metrics, checks = await _load(session, year)
    q_lower = q.strip().lower()
    items: list[dict[str, Any]] = []
    for b in sorted(brokers, key=lambda x: x.name.lower()):
        m = metrics.get(b.broker_id)
        rights = checks.get((b.broker_id, "rights"))
        website = checks.get((b.broker_id, "website"))
        if q_lower:
            hay = " ".join(
                filter(None, [b.name, b.dba, b.website, b.email, b.city, b.state])
            ).lower()
            if q_lower not in hay:
                continue
        if category and category in CATEGORY_FIELDS and not getattr(b, CATEGORY_FIELDS[category][0]):
            continue
        if sold_to and sold_to in SOLD_FIELDS and not getattr(b, SOLD_FIELDS[sold_to][0]):
            continue
        if status == "broken" and not (rights and rights.http_status is not None and rights.http_status != 200):
            continue
        if status == "homepage_only" and not b.rights_is_homepage:
            continue
        if status == "email_mismatch" and not b.email_domain_mismatch:
            continue
        if status == "high_denial" and not (
            m and m.delete_total is not None and m.delete_total >= 50 and m.denial_rate is not None and m.denial_rate > 0.5
        ):
            continue
        if status == "slow" and not (m and m.delete_median_days is not None and m.delete_median_days > 45):
            continue
        if status == "not_checked" and rights is not None:
            continue
        items.append(_serialize(b, m, rights, website))

    return {"total": len(items), "limit": limit, "offset": offset, "items": items[offset : offset + limit]}


@app.get("/api/registry/{broker_id}")
async def registry_detail(
    broker_id: str,
    year: int = Query(default=settings.registry_year),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    brokers, metrics, checks = await _load(session, year)
    broker = next((b for b in brokers if b.broker_id == broker_id), None)
    if broker is None:
        raise HTTPException(status_code=404, detail="Broker not found")
    return _serialize(
        broker,
        metrics.get(broker_id),
        checks.get((broker_id, "rights")),
        checks.get((broker_id, "website")),
        detail=True,
    )
