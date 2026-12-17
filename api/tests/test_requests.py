from datetime import datetime, timezone

from app.deadlines.calculator import compute_deadlines
from app.models import RequestRecord
from app.requests.escalation import build_escalation
from app.requests.service import request_to_dict


def make_record(request_type: str = "know", jurisdiction: str = "CA") -> RequestRecord:
    sent = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
    deadlines = compute_deadlines(sent, request_type, jurisdiction)
    return RequestRecord(
        id=1,
        lookup_id="lookup-1",
        company="acme.com",
        request_type=request_type,
        jurisdiction=jurisdiction,
        sent_at=sent,
        status="sent",
        notes="",
        ack_due_at=deadlines["ack_due_at"],
        response_due_at=deadlines["response_due_at"],
        optout_due_at=deadlines["optout_due_at"],
        extension_due_at=deadlines["extension_due_at"],
    )


def test_request_clocks_on_track():
    record = make_record()
    now = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
    data = request_to_dict(record, now=now)
    keys = [c["key"] for c in data["clocks"]]
    assert keys == ["ack", "response", "extension"]
    assert data["overdue"] is False
    assert data["escalation_available"] is False
    assert data["request_label"] == "Right to know"


def test_request_clocks_overdue_and_escalation_available():
    record = make_record()
    now = datetime(2027, 2, 1, 12, 0, tzinfo=timezone.utc)
    data = request_to_dict(record, now=now)
    assert data["overdue"] is True
    assert "response" in data["overdue_clocks"]
    assert data["escalation_available"] is True
    response_clock = next(c for c in data["clocks"] if c["key"] == "response")
    assert response_clock["overdue"] is True
    assert "overdue" in response_clock["text"]


def test_replied_request_not_overdue():
    record = make_record()
    record.status = "replied"
    now = datetime(2027, 2, 1, 12, 0, tzinfo=timezone.utc)
    data = request_to_dict(record, now=now)
    assert data["overdue"] is False
    assert data["escalation_available"] is False


def test_ccpa_escalation_draft():
    record = make_record()
    body = build_escalation(record)
    assert "acme.com" in body
    assert "California Privacy Protection Agency" in body
    assert "California Attorney General" in body
    assert "Complaint draft" in body
    assert "[Full name]" in body


def test_eu_escalation_draft():
    record = make_record(jurisdiction="EU")
    body = build_escalation(record)
    assert "supervisory authority" in body
    assert "acme.com" in body
