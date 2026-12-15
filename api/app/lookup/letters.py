from __future__ import annotations

REQUEST_LABELS = {
    "know": "Right to know",
    "delete": "Delete",
    "correct": "Correct",
    "optout": "Opt out of sale/share",
}


def build_letter(
    request_type: str,
    jurisdiction: str,
    company: str,
    *,
    route_email: str | None = None,
) -> str:
    """Return a copy-ready request letter with placeholders. Not legal advice."""
    header = f"To: {route_email}\n" if route_email else ""
    if jurisdiction.upper() == "EU":
        subject = {
            "know": "Subject: Data Subject Access Request (GDPR Article 15)",
            "delete": "Subject: Request for Erasure (GDPR Article 17)",
            "correct": "Subject: Request for Rectification (GDPR Article 16)",
            "optout": "Subject: Objection to Processing / Opt-Out Request (GDPR Article 21)",
        }.get(request_type, "Subject: Data Subject Request")
        body = {
            "know": "Under the GDPR, I request access to the personal data you hold about me, including a copy of the data, the purposes of processing, the categories of data, the recipients, and the retention period.",
            "delete": "Under the GDPR, I request that you erase the personal data you hold about me without undue delay, subject to applicable exceptions.",
            "correct": "Under the GDPR, I request that you rectify inaccurate personal data you hold about me and complete any incomplete data.",
            "optout": "Under the GDPR, I object to the processing of my personal data for direct marketing and any related sale or sharing, and request that you stop that processing.",
        }.get(request_type, "Under the GDPR, I request that you respond to my data subject request.")
        deadline = "Please respond within one month. If you need an extension of up to two additional months, please notify me within the first month with reasons."
    else:
        subject = {
            "know": "Subject: Request to Know — California Consumer Privacy Act",
            "delete": "Subject: Request to Delete — California Consumer Privacy Act",
            "correct": "Subject: Request to Correct — California Consumer Privacy Act",
            "optout": "Subject: Request to Opt Out of Sale/Sharing — California Consumer Privacy Act",
        }.get(request_type, "Subject: California Privacy Request")
        body = {
            "know": "I am a California resident. Under the CCPA/CPRA, I request that you disclose the categories and specific pieces of personal information you have collected about me, the sources, the purposes, and the categories of third parties with whom you share it.",
            "delete": "I am a California resident. Under the CCPA/CPRA, I request that you delete the personal information you have collected about me, and direct any service providers or contractors to do the same.",
            "correct": "I am a California resident. Under the CCPA/CPRA, I request that you correct inaccurate personal information you have collected about me.",
            "optout": "I am a California resident. Under the CCPA/CPRA, I request that you stop selling or sharing my personal information and limit the use of any sensitive personal information as applicable.",
        }.get(request_type, "I am a California resident and I am exercising my privacy rights under the CCPA/CPRA.")
        deadline = "Please confirm receipt within 10 business days and respond within 45 calendar days. If you need the 45-day extension, please notify me."

    return (
        f"{header}{subject}\n\n"
        f"Dear {company} Privacy Team,\n\n"
        f"{body}\n\n"
        f"{deadline}\n\n"
        "Please contact me at the email address below if you need to verify my identity. Do not request more sensitive information than is necessary.\n\n"
        "Sincerely,\n"
        "[Full name]\n"
        "[Email address]\n"
        "[Account email or other identifier, if applicable]"
    )
