from __future__ import annotations

import csv
import io
import re
from datetime import datetime, timezone
from typing import Any, Optional
from urllib.parse import urlparse

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import RegistryBroker, RegistryMetric

CURRENT_YEAR = 2026
EXPECTED_COLUMNS = 78


def clean(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def parse_bool(value: Any) -> bool:
    s = clean(value).lower()
    if not s:
        return False
    return s in {"yes", "y", "true", "1", "x"} or s.startswith("yes")


def parse_num(value: Any) -> Optional[float | int]:
    s = clean(value).replace(",", "").replace("$", "")
    if not s or s.lower() in {"n/a", "na", "none", "null", "-"}:
        return None
    try:
        f = float(s)
    except ValueError:
        return None
    return int(f) if f.is_integer() else f


def normalize_url(value: Any) -> Optional[str]:
    s = clean(value)
    if not s:
        return None
    if not re.match(r"^https?://", s, re.I):
        s = "https://" + s.lstrip("/")
    return s.strip()


def host_of(url: Optional[str]) -> Optional[str]:
    if not url:
        return None
    parsed = urlparse(url)
    host = (parsed.netloc or "").lower().split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    return host or None


def email_domain(email: Optional[str]) -> Optional[str]:
    if not email or "@" not in email:
        return None
    return email.rsplit("@", 1)[1].strip().lower().removeprefix("www.")


def is_homepage(url: Optional[str], website: Optional[str]) -> bool:
    if not url or not website:
        return False
    u = urlparse(url)
    w = urlparse(website)
    u_path = (u.path or "/").rstrip("/") or "/"
    w_path = (w.path or "/").rstrip("/") or "/"
    return host_of(url) == host_of(website) and u_path == w_path and u_path == "/"


def parse_rows(csv_text: str, year: int = CURRENT_YEAR) -> list[dict[str, Any]]:
    """Parse the CPPA registry CSV into normalized row dicts.

    The current CPPA CSV has 78 columns (quoted commas made it look like 98
    when naively splitting on commas). We map by position because the header
    punctuation is inconsistent across years.
    """
    reader = csv.reader(io.StringIO(csv_text.lstrip("\ufeff")))
    rows = list(reader)
    if not rows:
        return []
    header = rows[0]
    if len(header) < EXPECTED_COLUMNS:
        raise ValueError(f"Unexpected registry CSV: expected >= {EXPECTED_COLUMNS} columns, got {len(header)}")

    parsed: list[dict[str, Any]] = []
    for row in rows[1:]:
        if not row or not any(clean(c) for c in row):
            continue
        row = list(row) + [""] * (EXPECTED_COLUMNS - len(row))

        def v(i: int) -> str:
            return clean(row[i])

        website_raw = v(3)
        rights_raw = v(11)
        website = normalize_url(website_raw)
        rights_url = normalize_url(rights_raw)
        email = v(4) or None
        web_host = host_of(website)
        email_host = email_domain(email)

        metrics_json = {
            "delete": {
                "total": parse_num(row[47]),
                "whole": parse_num(row[48]),
                "part": parse_num(row[49]),
                "denied": parse_num(row[50]),
                "mean_days": parse_num(row[51]),
                "median_days": parse_num(row[52]),
            },
            "know_collected": {
                "total": parse_num(row[53]),
                "whole": parse_num(row[54]),
                "part": parse_num(row[55]),
                "denied": parse_num(row[56]),
                "mean_days": parse_num(row[57]),
                "median_days": parse_num(row[58]),
            },
            "know_sold": {
                "total": parse_num(row[59]),
                "whole": parse_num(row[60]),
                "part": parse_num(row[61]),
                "denied": parse_num(row[62]),
                "mean_days": parse_num(row[63]),
                "median_days": parse_num(row[64]),
            },
            "optout": {
                "total": parse_num(row[65]),
                "whole": parse_num(row[66]),
                "part": parse_num(row[67]),
                "denied": parse_num(row[68]),
                "mean_days": parse_num(row[69]),
                "median_days": parse_num(row[70]),
            },
            "limit": {
                "total": parse_num(row[71]),
                "whole": parse_num(row[72]),
                "part": parse_num(row[73]),
                "denied": parse_num(row[74]),
                "mean_days": parse_num(row[75]),
                "median_days": parse_num(row[76]),
            },
            "comments": v(77) or None,
        }

        delete_total = metrics_json["delete"]["total"]
        delete_whole = metrics_json["delete"]["whole"]
        delete_denied = metrics_json["delete"]["denied"]
        fulfillment_rate = (
            round(delete_whole / delete_total, 4)
            if delete_total and delete_total > 0 and delete_whole is not None
            else None
        )
        denial_rate = (
            round(delete_denied / delete_total, 4)
            if delete_total and delete_total > 0 and delete_denied is not None
            else None
        )

        parsed.append(
            {
                "broker_id": v(0) or f"row-{len(parsed) + 1}",
                "year": year,
                "name": v(1) or "Unknown broker",
                "dba": v(2) or None,
                "website": website,
                "website_domain": web_host,
                "email": email,
                "phone": v(5) or None,
                "address": v(6) or None,
                "city": v(7) or None,
                "state": v(8) or None,
                "zip_code": v(9) or None,
                "country": v(10) or None,
                "rights_url": rights_url,
                "rights_domain": host_of(rights_url),
                "rights_url_bare": bool(rights_raw) and not re.match(r"^https?://", rights_raw, re.I),
                "rights_is_homepage": is_homepage(rights_url, website),
                "email_domain_mismatch": bool(web_host and email_host and web_host != email_host),
                "collects_minors": parse_bool(row[12]),
                "collects_logins": parse_bool(row[13]),
                "collects_gov_id": parse_bool(row[14]),
                "collects_citizenship": parse_bool(row[15]),
                "collects_union": parse_bool(row[16]),
                "collects_sexual_orientation": parse_bool(row[17]),
                "collects_gender_identity": parse_bool(row[18]),
                "collects_biometric": parse_bool(row[19]),
                "collects_geolocation": parse_bool(row[20]),
                "collects_reproductive_health": parse_bool(row[21]),
                "sold_foreign_actor": parse_bool(row[22]),
                "sold_federal_gov": parse_bool(row[23]),
                "sold_state_govs": parse_bool(row[24]),
                "sold_law_enforcement": parse_bool(row[25]),
                "sold_genai": parse_bool(row[26]),
                "regulated_fcra": parse_bool(row[27]),
                "regulated_glba": parse_bool(row[31]),
                "regulated_iippa": parse_bool(row[35]),
                "regulated_cmia": parse_bool(row[39]),
                "regulated_hipaa": parse_bool(row[43]),
                "metrics_json": metrics_json,
                "delete_total": delete_total,
                "delete_whole": delete_whole,
                "delete_part": metrics_json["delete"]["part"],
                "delete_denied": delete_denied,
                "delete_median_days": metrics_json["delete"]["median_days"],
                "optout_total": metrics_json["optout"]["total"],
                "optout_whole": metrics_json["optout"]["whole"],
                "optout_denied": metrics_json["optout"]["denied"],
                "optout_median_days": metrics_json["optout"]["median_days"],
                "fulfillment_rate": fulfillment_rate,
                "denial_rate": denial_rate,
            }
        )
    return parsed


def summarize(parsed: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(parsed)
    high_denial = [
        p
        for p in parsed
        if p.get("delete_total") is not None
        and p["delete_total"] >= 50
        and p.get("denial_rate") is not None
        and p["denial_rate"] > 0.5
    ]
    slow = [
        p
        for p in parsed
        if p.get("delete_median_days") is not None and p["delete_median_days"] > 45
    ]
    return {
        "total_brokers": total,
        "rights_urls_homepage": sum(1 for p in parsed if p["rights_is_homepage"]),
        "rights_urls_bare": sum(1 for p in parsed if p["rights_url_bare"]),
        "email_domain_mismatch": sum(1 for p in parsed if p["email_domain_mismatch"]),
        "high_denial_brokers": len(high_denial),
        "slow_response_brokers": len(slow),
        "delete_requests_total": int(sum(p["delete_total"] or 0 for p in parsed)),
        "optout_requests_total": int(sum(p["optout_total"] or 0 for p in parsed)),
    }


async def ingest_registry(
    session: AsyncSession,
    csv_text: str,
    *,
    year: int = CURRENT_YEAR,
    source_url: str = "",
) -> dict[str, Any]:
    parsed = parse_rows(csv_text, year=year)

    await session.execute(delete(RegistryBroker).where(RegistryBroker.year == year))
    await session.execute(delete(RegistryMetric).where(RegistryMetric.year == year))

    now = datetime.now(timezone.utc)
    for p in parsed:
        session.add(
            RegistryBroker(
                broker_id=p["broker_id"],
                year=year,
                name=p["name"],
                dba=p["dba"],
                website=p["website"],
                website_domain=p["website_domain"],
                email=p["email"],
                phone=p["phone"],
                address=p["address"],
                city=p["city"],
                state=p["state"],
                zip_code=p["zip_code"],
                country=p["country"],
                rights_url=p["rights_url"],
                rights_domain=p["rights_domain"],
                rights_url_bare=p["rights_url_bare"],
                rights_is_homepage=p["rights_is_homepage"],
                email_domain_mismatch=p["email_domain_mismatch"],
                collects_minors=p["collects_minors"],
                collects_logins=p["collects_logins"],
                collects_gov_id=p["collects_gov_id"],
                collects_citizenship=p["collects_citizenship"],
                collects_union=p["collects_union"],
                collects_sexual_orientation=p["collects_sexual_orientation"],
                collects_gender_identity=p["collects_gender_identity"],
                collects_biometric=p["collects_biometric"],
                collects_geolocation=p["collects_geolocation"],
                collects_reproductive_health=p["collects_reproductive_health"],
                sold_foreign_actor=p["sold_foreign_actor"],
                sold_federal_gov=p["sold_federal_gov"],
                sold_state_govs=p["sold_state_govs"],
                sold_law_enforcement=p["sold_law_enforcement"],
                sold_genai=p["sold_genai"],
                regulated_fcra=p["regulated_fcra"],
                regulated_glba=p["regulated_glba"],
                regulated_iippa=p["regulated_iippa"],
                regulated_cmia=p["regulated_cmia"],
                regulated_hipaa=p["regulated_hipaa"],
                source_url=source_url or None,
                retrieved_at=now,
            )
        )
        session.add(
            RegistryMetric(
                broker_id=p["broker_id"],
                year=year,
                delete_total=p["delete_total"],
                delete_whole=p["delete_whole"],
                delete_part=p["delete_part"],
                delete_denied=p["delete_denied"],
                delete_median_days=p["delete_median_days"],
                optout_total=p["optout_total"],
                optout_whole=p["optout_whole"],
                optout_denied=p["optout_denied"],
                optout_median_days=p["optout_median_days"],
                fulfillment_rate=p["fulfillment_rate"],
                denial_rate=p["denial_rate"],
                metrics_json=p["metrics_json"],
            )
        )
    await session.commit()
    return summarize(parsed)
