from datetime import date, datetime, timezone

from app.deadlines.calculator import (
    add_business_days,
    add_months,
    compute_deadlines,
    us_federal_holidays,
)


def test_business_days_simple():
    # Tue Dec 1, 2026 + 10 business days = Tue Dec 15, 2026 (no holidays in range)
    assert add_business_days(date(2026, 12, 1), 10) == date(2026, 12, 15)


def test_business_days_skip_christmas():
    # Mon Dec 21 + 5 business days: 22, 23, 24, (25 holiday), 28, 29 -> Tue Dec 29
    assert date(2026, 12, 25) in us_federal_holidays(2026)
    assert add_business_days(date(2026, 12, 21), 5) == date(2026, 12, 29)


def test_add_months_month_end():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2026, 12, 15), 1) == date(2027, 1, 15)
    assert add_months(date(2026, 12, 15), 3) == date(2027, 3, 15)


def test_ccpa_know_delete_correct_deadlines():
    sent = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
    deadlines = compute_deadlines(sent, "know", "CA")
    assert deadlines["ack_due_at"].date() == date(2026, 12, 30)  # 10 business days
    assert deadlines["response_due_at"].date() == date(2027, 1, 29)  # +45 calendar days
    assert deadlines["extension_due_at"].date() == date(2027, 3, 15)  # +90 calendar days
    assert deadlines["optout_due_at"] is None


def test_ccpa_optout_deadline():
    sent = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    deadlines = compute_deadlines(sent, "optout", "CA")
    assert deadlines["optout_due_at"].date() == date(2026, 12, 22)  # 15 business days
    assert deadlines["ack_due_at"] is None
    assert deadlines["response_due_at"] is None


def test_gdpr_deadlines():
    sent = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
    deadlines = compute_deadlines(sent, "know", "EU")
    assert deadlines["response_due_at"].date() == date(2027, 1, 15)
    assert deadlines["extension_due_at"].date() == date(2027, 3, 15)
    assert deadlines["ack_due_at"] is None
    assert deadlines["optout_due_at"] is None
