from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from ..models import RequestRecord

REQUEST_LABELS = {
    "know": "Right to know",
    "delete": "Delete",
    "correct": "Correct",
    "optout": "Opt out of sale/share",
}


def as_utc(value: Optional[datetime]) -> Optional[datetime]:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _iso(value: Optional[datetime]) -> Optional[str]:
    dt = as_utc(value)
    return dt.isoformat() if dt else None


def _clock(key: str, label: str, due_at: Optional[datetime], now: datetime, status: str) -> Optional[dict[str, Any]]:
    if due_at is None:
        return None
    due = as_utc(due_at)
    assert due is not None
    days = (due.date() - now.date()).days
    if key == "extension":
        return {
            "key": key,
            "label": label,
            "due_at": due.isoformat(),
            "days_remaining": days,
            "overdue": False,
            "text": f"{label}: {due.strftime('%b %d, %Y')}",
        }
    overdue = status == "sent" and now > due
    if overdue:
        text = f"{label} overdue by {abs(days)} day(s)"
    elif days == 0:
        text = f"{label} due today"
    else:
        text = f"{label} in {days} day(s)"
    return {
        "key": key,
        "label": label,
        "due_at": due.isoformat(),
        "days_remaining": days,
        "overdue": overdue,
        "text": text,
    }


def request_to_dict(record: RequestRecord, now: Optional[datetime] = None) -> dict[str, Any]:
    now_utc = as_utc(now) or datetime.now(timezone.utc)
    clocks: list[dict[str, Any]] = []
    for key, label, due in [
        ("ack", "Ack due", record.ack_due_at),
        ("optout", "Opt-out due", record.optout_due_at),
        ("response", "Response due", record.response_due_at),
        ("extension", "Max response if extended", record.extension_due_at),
    ]:
        clock = _clock(key, label, due, now_utc, record.status)
        if clock is not None:
            clocks.append(clock)
    overdue_clocks = [c["key"] for c in clocks if c["overdue"] and c["key"] != "extension"]
    return {
        "id": record.id,
        "lookup_id": record.lookup_id,
        "company": record.company,
        "request_type": record.request_type,
        "request_label": REQUEST_LABELS.get(record.request_type, record.request_type),
        "jurisdiction": record.jurisdiction,
        "sent_at": _iso(record.sent_at),
        "ack_due_at": _iso(record.ack_due_at),
        "response_due_at": _iso(record.response_due_at),
        "optout_due_at": _iso(record.optout_due_at),
        "extension_due_at": _iso(record.extension_due_at),
        "status": record.status,
        "notes": record.notes or "",
        "clocks": clocks,
        "overdue": bool(overdue_clocks),
        "overdue_clocks": overdue_clocks,
        "escalation_available": bool(overdue_clocks) and record.status == "sent",
    }
