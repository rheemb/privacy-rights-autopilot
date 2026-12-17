from __future__ import annotations

import asyncio
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.models import RegistryBroker, RegistryLinkCheck, RegistryMetric  # noqa: E402
from app.registry.score import score_publishing_health  # noqa: E402


def health_for(broker: RegistryBroker, rights: RegistryLinkCheck | None, website: RegistryLinkCheck | None):
    if rights is None and website is None:
        return None
    return score_publishing_health(
        rights_status=rights.http_status if rights else None,
        rights_language_found=bool(rights and rights.language_found),
        email=broker.email,
        email_domain_matches=bool(broker.email and broker.website_domain and not broker.email_domain_mismatch),
        website_status=website.http_status if website else None,
        rights_is_homepage=broker.rights_is_homepage,
    )


async def main() -> None:
    await init_db()
    async with SessionLocal() as session:
        brokers = list(
            (await session.execute(select(RegistryBroker).where(RegistryBroker.year == 2026).order_by(RegistryBroker.name))).scalars().all()
        )
        metrics = {
            m.broker_id: m
            for m in (await session.execute(select(RegistryMetric).where(RegistryMetric.year == 2026))).scalars().all()
        }
        checks = list((await session.execute(select(RegistryLinkCheck).where(RegistryLinkCheck.year == 2026))).scalars().all())

    latest: dict[tuple[str, str], RegistryLinkCheck] = {}
    for check in sorted(checks, key=lambda c: c.checked_at, reverse=True):
        latest.setdefault((check.broker_id, check.kind), check)

    missing_checks = 0
    bad_scores = 0
    bad_checked_at = 0
    rights_200 = broken = errors = language = 0
    for broker in brokers:
        rights = latest.get((broker.broker_id, "rights"))
        website = latest.get((broker.broker_id, "website"))
        if rights is None or website is None:
            missing_checks += 1
        if rights is not None:
            if rights.http_status == 200:
                rights_200 += 1
            elif rights.http_status is not None:
                broken += 1
            if rights.error:
                errors += 1
            if rights.language_found:
                language += 1
            if rights.checked_at is None:
                bad_checked_at += 1
        score = health_for(broker, rights, website)
        if score is not None and score.total != sum(score.subscores.values()):
            bad_scores += 1

    sample_indices = [round(i * (len(brokers) - 1) / 19) for i in range(20)]
    sample = [brokers[i] for i in sample_indices]

    lines = [
        "# Audit Spot Check",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "## Consistency checks (all 625 brokers)",
        "",
        f"- Brokers: {len(brokers)}",
        f"- Link checks: {len(checks)} (expected 1,250 = 2 per broker)",
        f"- Brokers missing a website or rights check: {missing_checks}",
        f"- Publishing-health score mismatches (total != sum of subscores): {bad_scores}",
        f"- Rights checks missing checked_at: {bad_checked_at}",
        f"- Rights links 200: {rights_200}",
        f"- Rights links non-200: {broken}",
        f"- Rights check errors (network/timeout): {errors}",
        f"- Rights pages with consumer-rights language: {language}",
        "",
        "## 20-broker sample (evenly spaced across sorted registry)",
        "",
        "| Broker | Rights status | Language found | Publishing health | Checked (UTC) |",
        "|---|---|---|---|---|",
    ]
    for broker in sample:
        rights = latest.get((broker.broker_id, "rights"))
        website = latest.get((broker.broker_id, "website"))
        score = health_for(broker, rights, website)
        checked = rights.checked_at.strftime("%Y-%m-%d") if rights and rights.checked_at else "—"
        status = rights.http_status if rights and rights.http_status is not None else ("error" if rights and rights.error else "—")
        lines.append(
            f"| {broker.name.replace('|', '/')} | {status} | {str(bool(rights and rights.language_found)).lower()} | "
            f"{score.total if score else '—'}/100 | {checked} |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Publishing health is a factual link-health/completeness heuristic, not a legal compliance verdict.",
            "- Self-reported metrics come from the CPPA registry filing and are not independently verified.",
            "- Non-200 includes 403/404/redirect-loop responses observed at audit time; errors are network/timeout failures.",
            "",
        ]
    )
    out = ROOT.parent / "docs" / "audit-spot-check.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")
    print(f"brokers={len(brokers)} checks={len(checks)} missing={missing_checks} bad_scores={bad_scores} 200={rights_200} broken={broken} errors={errors} language={language}")


if __name__ == "__main__":
    asyncio.run(main())
