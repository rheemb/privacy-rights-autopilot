from __future__ import annotations

import io
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _esc(value: Any) -> str:
    return escape(str(value if value is not None else "")).replace("\n", "<br/>")


def _pct(value: Any) -> str:
    if value is None:
        return "—"
    try:
        return f"{round(float(value) * 100)}%"
    except (TypeError, ValueError):
        return "—"


def build_lookup_pdf(result: dict[str, Any]) -> bytes:
    """Generate a self-contained PDF report for a lookup result."""
    buffer = io.BytesIO()
    domain = result.get("domain", "")
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title=f"Privacy Rights Autopilot — {domain}",
        author="Privacy Rights Autopilot",
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=styles["Title"], fontSize=18, leading=22, spaceAfter=4, alignment=0)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, leading=15, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("Body2", parent=styles["BodyText"], fontSize=9.5, leading=13, spaceAfter=3)
    small = ParagraphStyle("Small2", parent=styles["BodyText"], fontSize=8, leading=10.5, textColor=colors.HexColor("#64748b"))
    quote = ParagraphStyle(
        "Quote2",
        parent=styles["BodyText"],
        fontName="Courier",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#334155"),
        leftIndent=6,
        spaceAfter=2,
    )

    story: list[Any] = []
    story.append(Paragraph("Privacy Rights Autopilot", title_style))
    story.append(Paragraph("Lookup report", h2))

    meta = [
        ["Domain", domain],
        ["Jurisdiction", "European Union (GDPR)" if result.get("jurisdiction") == "EU" else "California (CCPA/CPRA)"],
        ["Checked", result.get("checkedAt", "")],
        ["Lookup ID", result.get("id", "")],
    ]
    table = Table(meta, colWidths=[1.2 * inch, 5.5 * inch])
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#475569")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(table)
    if result.get("savedFallback"):
        story.append(Spacer(1, 6))
        story.append(
            Paragraph(
                "Some routes are saved results from an earlier check because the live lookup could not verify them.",
                small,
            )
        )

    story.append(Paragraph("Request routes", h2))
    requests = result.get("requests") or []
    if not requests:
        story.append(Paragraph("No request routes were requested.", body))
    for request in requests:
        label = request.get("label") or request.get("type", "")
        status = request.get("status", "")
        story.append(Paragraph(f"<b>{_esc(label)}</b> — {_esc(status)}", body))
        if request.get("saved"):
            story.append(Paragraph(f"Saved result — last checked {_esc(request.get('savedCheckedAt', ''))}", small))
        if request.get("conflictNote"):
            story.append(Paragraph(_esc(request["conflictNote"]), body))
        if request.get("routeValue"):
            route_label = request.get("routeLabel")
            prefix = f"{route_label} — " if route_label else ""
            story.append(
                Paragraph(
                    f"Route: {_esc(prefix)}{_esc(request['routeValue'])} "
                    f"({_esc(request.get('routeType', ''))}; confidence {_esc(request.get('confidence', ''))})",
                    body,
                )
            )
        if request.get("steps"):
            story.append(Paragraph("Steps: " + "; ".join(_esc(step) for step in request["steps"]), body))
        for ev in request.get("evidence") or []:
            story.append(Paragraph(f'"{_esc(ev.get("quote", ""))}"', quote))
            story.append(
                Paragraph(
                    f"Source: {_esc(ev.get('sourceType', ''))} — {_esc(ev.get('sourceUrl', ''))} "
                    f"(checked {_esc(ev.get('checkedAt', ''))})",
                    small,
                )
            )
        if request.get("officialPrivacyPage") and not request.get("routeValue"):
            story.append(Paragraph(f"Official privacy page: {_esc(request['officialPrivacyPage'])}", body))
        if request.get("letter"):
            story.append(Paragraph("Copy-ready request letter", body))
            story.append(Paragraph(_esc(request["letter"]), quote))
        story.append(Spacer(1, 6))

    registry = result.get("registry") or {}
    story.append(Paragraph("Registry check", h2))
    if registry.get("registered"):
        metrics = registry.get("metrics") or {}
        story.append(Paragraph(f"Registered California data broker: {_esc(registry.get('name', ''))}", body))
        health = registry.get("health")
        story.append(Paragraph(f"Publishing health: {health}/100" if health is not None else "Publishing health: not audited", body))
        median = metrics.get("medianDays")
        total = metrics.get("deleteTotal")
        story.append(
            Paragraph(
                "Self-reported: "
                f"fulfilled {_pct(metrics.get('fulfillmentRate'))}, "
                f"denied {_pct(metrics.get('denialRate'))}, "
                f"median {median if median is not None else '—'} days, "
                f"delete requests {total if total is not None else '—'}",
                body,
            )
        )
        if registry.get("soldTo"):
            story.append(Paragraph("Registry filing reports sold/shared to: " + ", ".join(_esc(x) for x in registry["soldTo"]), body))
        story.append(Paragraph("Self-reported metrics are not independently verified.", small))
    else:
        story.append(
            Paragraph(
                "Not found in the 2026 California Data Broker Registry. Absence from the registry does not by itself mean non-compliance.",
                body,
            )
        )

    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            "General information, not legal advice. The app never submits requests for you. You fill in identifying details locally and submit through the official channel.",
            small,
        )
    )

    doc.build(story)
    return buffer.getvalue()
