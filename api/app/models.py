from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class RegistryBroker(Base):
    __tablename__ = "registry_brokers"
    __table_args__ = (UniqueConstraint("broker_id", "year", name="uq_registry_broker_year"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    broker_id: Mapped[str] = mapped_column(String(64), index=True)
    year: Mapped[int] = mapped_column(Integer, index=True)
    name: Mapped[str] = mapped_column(String(512))
    dba: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    website_domain: Mapped[Optional[str]] = mapped_column(Text, nullable=True, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(320), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    zip_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    rights_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rights_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    rights_url_bare: Mapped[bool] = mapped_column(Boolean, default=False)
    rights_is_homepage: Mapped[bool] = mapped_column(Boolean, default=False)
    email_domain_mismatch: Mapped[bool] = mapped_column(Boolean, default=False)

    collects_minors: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_logins: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_gov_id: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_citizenship: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_union: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_sexual_orientation: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_gender_identity: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_biometric: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_geolocation: Mapped[bool] = mapped_column(Boolean, default=False)
    collects_reproductive_health: Mapped[bool] = mapped_column(Boolean, default=False)

    sold_foreign_actor: Mapped[bool] = mapped_column(Boolean, default=False)
    sold_federal_gov: Mapped[bool] = mapped_column(Boolean, default=False)
    sold_state_govs: Mapped[bool] = mapped_column(Boolean, default=False)
    sold_law_enforcement: Mapped[bool] = mapped_column(Boolean, default=False)
    sold_genai: Mapped[bool] = mapped_column(Boolean, default=False)

    regulated_fcra: Mapped[bool] = mapped_column(Boolean, default=False)
    regulated_glba: Mapped[bool] = mapped_column(Boolean, default=False)
    regulated_iippa: Mapped[bool] = mapped_column(Boolean, default=False)
    regulated_cmia: Mapped[bool] = mapped_column(Boolean, default=False)
    regulated_hipaa: Mapped[bool] = mapped_column(Boolean, default=False)

    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class RegistryMetric(Base):
    __tablename__ = "registry_metrics"
    __table_args__ = (UniqueConstraint("broker_id", "year", name="uq_registry_metric_year"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    broker_id: Mapped[str] = mapped_column(String(64), index=True)
    year: Mapped[int] = mapped_column(Integer, index=True)

    delete_total: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    delete_whole: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    delete_part: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    delete_denied: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    delete_median_days: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    optout_total: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    optout_whole: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    optout_denied: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    optout_median_days: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    fulfillment_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    denial_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    metrics_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class RegistryLinkCheck(Base):
    __tablename__ = "registry_link_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    broker_id: Mapped[str] = mapped_column(String(64), index=True)
    year: Mapped[int] = mapped_column(Integer, index=True)
    kind: Mapped[str] = mapped_column(String(16))  # website | rights
    url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    http_status: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    final_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    redirected: Mapped[bool] = mapped_column(Boolean, default=False)
    content_type: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    language_found: Mapped[bool] = mapped_column(Boolean, default=False)
    is_homepage: Mapped[bool] = mapped_column(Boolean, default=False)
    snippet: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Lookup(Base):
    __tablename__ = "lookups"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    domain: Mapped[str] = mapped_column(String(255), index=True)
    request_types: Mapped[list[str]] = mapped_column(JSON, default=list)
    jurisdiction: Mapped[str] = mapped_column(String(32), default="CA")
    status: Mapped[str] = mapped_column(String(32), default="queued")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    result: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)


class RequestRecord(Base):
    __tablename__ = "requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lookup_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    company: Mapped[str] = mapped_column(String(255))
    request_type: Mapped[str] = mapped_column(String(32))
    jurisdiction: Mapped[str] = mapped_column(String(32), default="CA")
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ack_due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    response_due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    optout_due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    extension_due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="sent")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class FallbackUsage(Base):
    __tablename__ = "fallback_usage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider: Mapped[str] = mapped_column(String(32), index=True)
    day: Mapped[str] = mapped_column(String(10), index=True)  # YYYY-MM-DD
    month: Mapped[str] = mapped_column(String(7), index=True)  # YYYY-MM
    requests: Mapped[int] = mapped_column(Integer, default=0)
    units: Mapped[int] = mapped_column(Integer, default=0)


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lookup_id: Mapped[str] = mapped_column(String(36), index=True)
    agent: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32))
    message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
