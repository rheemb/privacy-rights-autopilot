from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class HealthScore:
    total: int
    subscores: dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {"total": self.total, "subscores": self.subscores}


def score_publishing_health(
    *,
    rights_status: int | None,
    rights_language_found: bool,
    email: str | None,
    email_domain_matches: bool,
    website_status: int | None,
    rights_is_homepage: bool,
) -> HealthScore:
    """Transparent 0-100 publishing-health score.

    This is a factual, link-health/completeness heuristic — not a legal
    compliance verdict. Self-reported request metrics are kept separate.
    """
    subscores = {
        "rights_url_resolves_200": 30 if rights_status == 200 else 0,
        "rights_language_found": 25 if rights_language_found else 0,
        "email_present": 15 if email else 0,
        "email_domain_matches": 10 if email_domain_matches else 0,
        "website_resolves": 10 if website_status == 200 else 0,
        "dedicated_rights_path": 10 if rights_status == 200 and not rights_is_homepage else 0,
    }
    return HealthScore(total=sum(subscores.values()), subscores=subscores)
