from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta, timezone
from typing import Optional

BREACH_72H_INFO = (
    "GDPR breach notification: controllers must notify the supervisory authority within 72 hours "
    "of becoming aware of a personal data breach, and notify affected individuals without undue "
    "delay when the risk is high. This is general information, not legal advice."
)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """weekday: Monday=0 ... Sunday=6; n is 1-based."""
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    last_day = calendar.monthrange(year, month)[1]
    d = date(year, month, last_day)
    offset = (d.weekday() - weekday) % 7
    return d - timedelta(days=offset)


def _observed(d: date) -> date:
    if d.weekday() == 5:  # Saturday -> Friday
        return d - timedelta(days=1)
    if d.weekday() == 6:  # Sunday -> Monday
        return d + timedelta(days=1)
    return d


def us_federal_holidays(year: int) -> set[date]:
    """US federal holidays (observed dates) for a calendar year."""
    holidays = {
        _observed(date(year, 1, 1)),          # New Year's Day
        _nth_weekday(year, 1, 0, 3),          # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),          # Washington's Birthday
        _last_weekday(year, 5, 0),            # Memorial Day
        _observed(date(year, 6, 19)),         # Juneteenth
        _observed(date(year, 7, 4)),          # Independence Day
        _nth_weekday(year, 9, 0, 1),          # Labor Day
        _nth_weekday(year, 10, 0, 2),         # Columbus Day
        _observed(date(year, 11, 11)),        # Veterans Day
        _nth_weekday(year, 11, 3, 4),         # Thanksgiving (4th Thursday)
        _observed(date(year, 12, 25)),        # Christmas Day
    }
    next_new_year = date(year + 1, 1, 1)
    if next_new_year.weekday() == 5:  # Jan 1 next year is Saturday -> observed Dec 31
        holidays.add(date(year, 12, 31))
    return holidays


def holiday_set(start_year: int, end_year: int) -> set[date]:
    result: set[date] = set()
    for year in range(start_year - 1, end_year + 2):
        result |= us_federal_holidays(year)
    return result


def add_business_days(start: date, days: int, holidays: Optional[set[date]] = None) -> date:
    """Add business days (Mon-Fri, excluding US federal holidays), starting the day after `start`."""
    if days <= 0:
        return start
    if holidays is None:
        holidays = holiday_set(start.year, start.year + 2)
    current = start
    added = 0
    while added < days:
        current += timedelta(days=1)
        if current.weekday() < 5 and current not in holidays:
            added += 1
    return current


def add_calendar_days(start: date, days: int) -> date:
    return start + timedelta(days=days)


def add_months(start: date, months: int) -> date:
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def compute_deadlines(sent_at: datetime, request_type: str, jurisdiction: str = "CA") -> dict[str, Optional[datetime]]:
    """Compute response clocks for a request.

    Rules implemented (general information, not legal advice):
    - CCPA/CPRA know/delete/correct: confirm receipt 10 business days; respond 45 calendar
      days; max 90 calendar days if a 45-day extension notice is given.
    - CCPA/CPRA opt-out of sale/sharing: honor within 15 business days.
    - GDPR: respond within 1 month; up to 3 months with a 2-month extension notice.
    Business days are Monday-Friday excluding US federal holidays.
    """
    if sent_at.tzinfo is None:
        sent_at = sent_at.replace(tzinfo=timezone.utc)
    tz = sent_at.tzinfo
    base = sent_at.date()

    def at(d: date) -> datetime:
        return datetime(d.year, d.month, d.day, tzinfo=tz)

    jurisdiction = (jurisdiction or "CA").upper()
    request_type = (request_type or "know").lower()

    if jurisdiction == "EU":
        return {
            "ack_due_at": None,
            "response_due_at": at(add_months(base, 1)),
            "optout_due_at": None,
            "extension_due_at": at(add_months(base, 3)),
        }

    if request_type == "optout":
        return {
            "ack_due_at": None,
            "response_due_at": None,
            "optout_due_at": at(add_business_days(base, 15)),
            "extension_due_at": None,
        }

    return {
        "ack_due_at": at(add_business_days(base, 10)),
        "response_due_at": at(add_calendar_days(base, 45)),
        "optout_due_at": None,
        "extension_due_at": at(add_calendar_days(base, 90)),
    }
