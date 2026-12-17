from __future__ import annotations

from datetime import datetime
from typing import Optional

from ..models import RequestRecord
from .service import REQUEST_LABELS, as_utc


def _fmt(value: Optional[datetime]) -> str:
    dt = as_utc(value)
    return dt.strftime("%b %d, %Y") if dt else "the applicable deadline"


def build_escalation(record: RequestRecord) -> str:
    """Return a follow-up + regulator complaint draft for an overdue request."""
    label = REQUEST_LABELS.get(record.request_type, record.request_type)
    sent = _fmt(record.sent_at)
    due = record.optout_due_at or record.response_due_at or record.ack_due_at
    due_str = _fmt(due)
    jurisdiction = (record.jurisdiction or "CA").upper()

    if jurisdiction == "EU":
        return (
            f"To: {record.company} Privacy Team\n"
            f"Subject: Follow-up on {label} request — overdue response\n\n"
            f"I submitted a {label.lower()} request on {sent}. The response deadline of {due_str} has passed and I have not received a substantive response.\n\n"
            "Please confirm the status of my request and respond without further delay.\n\n"
            "If I do not receive a response, I intend to lodge a complaint with the competent supervisory authority.\n\n"
            "Sincerely,\n[Full name]\n[Email address]\n\n"
            "---\n"
            "Complaint draft (competent supervisory authority)\n\n"
            f"I submitted a {label.lower()} request to {record.company} on {sent}. The response deadline of {due_str} has passed and the company has not responded. I am requesting that the supervisory authority review this failure to respond.\n\n"
            "[Add your contact details and any supporting confirmation numbers or dates.]\n"
        )

    return (
        f"To: {record.company} Privacy Team\n"
        f"Subject: Follow-up on {label} request — overdue response\n\n"
        f"I submitted a {label.lower()} request on {sent}. The response deadline of {due_str} has passed and I have not received a substantive response.\n\n"
        "Please confirm the status of my request and provide the requested information without further delay.\n\n"
        "If I do not receive a response, I intend to file a complaint with the California Privacy Protection Agency and the California Attorney General.\n\n"
        "Sincerely,\n[Full name]\n[Email address]\n\n"
        "---\n"
        "Complaint draft (California Privacy Protection Agency / California Attorney General)\n\n"
        f"I am a California resident. I submitted a {label.lower()} request to {record.company} on {sent}. The company has not responded by {due_str}, the deadline applicable under the CCPA/CPRA. I am requesting that the agency review this failure to respond.\n\n"
        "[Add your contact details and any supporting confirmation numbers or dates.]\n"
    )
