from app.registry.ingest import (
    email_domain,
    host_of,
    is_homepage,
    normalize_url,
    parse_bool,
    parse_num,
    parse_rows,
    summarize,
)
from app.registry.score import score_publishing_health


def _row(**overrides: str) -> list[str]:
    row = [""] * 78
    row[0] = "B-1"
    row[1] = "Acme Data LLC"
    row[3] = "acme.com"
    row[4] = "privacy@acme.com"
    row[11] = "acme.com/privacy"
    row[12] = "Yes"
    row[20] = "Yes"
    row[26] = "Yes"
    row[47] = "100"
    row[48] = "80"
    row[50] = "10"
    row[52] = "12"
    for k, v in overrides.items():
        row[int(k)] = v
    return row


def test_normalize_url_and_hosts():
    assert normalize_url("acme.com/privacy") == "https://acme.com/privacy"
    assert normalize_url("https://www.Acme.com/privacy") == "https://www.Acme.com/privacy"
    assert host_of("https://www.acme.com/privacy") == "acme.com"
    assert email_domain("privacy@acme.com") == "acme.com"
    assert is_homepage("https://acme.com", "https://www.acme.com") is True
    assert is_homepage("https://acme.com/privacy", "https://acme.com") is False


def test_parse_values():
    assert parse_bool("Yes") is True
    assert parse_bool("No") is False
    assert parse_bool("") is False
    assert parse_num("1,200") == 1200
    assert parse_num("12.5") == 12.5
    assert parse_num("") is None


def test_parse_rows_and_summary():
    import csv
    import io

    header = [f"col{i}" for i in range(78)]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(header)
    writer.writerow(_row())
    parsed = parse_rows(buf.getvalue(), year=2026)
    assert len(parsed) == 1
    p = parsed[0]
    assert p["name"] == "Acme Data LLC"
    assert p["collects_minors"] is True
    assert p["collects_geolocation"] is True
    assert p["sold_genai"] is True
    assert p["delete_total"] == 100
    assert p["denial_rate"] == 0.1
    stats = summarize(parsed)
    assert stats["total_brokers"] == 1
    assert stats["rights_urls_homepage"] == 0
    assert stats["email_domain_mismatch"] == 0


def test_publishing_health_score():
    score = score_publishing_health(
        rights_status=200,
        rights_language_found=True,
        email="privacy@acme.com",
        email_domain_matches=True,
        website_status=200,
        rights_is_homepage=False,
    )
    assert score.total == 100
    assert score.subscores["rights_url_resolves_200"] == 30
    broken = score_publishing_health(
        rights_status=404,
        rights_language_found=False,
        email="privacy@acme.com",
        email_domain_matches=False,
        website_status=200,
        rights_is_homepage=True,
    )
    assert broken.total == 25  # email 15 + website 10
