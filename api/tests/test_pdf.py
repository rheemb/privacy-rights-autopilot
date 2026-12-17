from app.export_pdf import build_lookup_pdf


def test_build_lookup_pdf_starts_with_pdf_header():
    result = {
        "id": "test-id",
        "domain": "acme.com",
        "jurisdiction": "CA",
        "checkedAt": "Dec 16, 2026",
        "requests": [
            {
                "type": "know",
                "label": "Right to know",
                "status": "verified",
                "routeType": "email",
                "routeValue": "privacy@acme.com",
                "confidence": "high",
                "evidence": [
                    {
                        "sourceUrl": "https://acme.com/privacy",
                        "sourceType": "Privacy policy",
                        "quote": "You may request access by emailing privacy@acme.com.",
                        "checkedAt": "Dec 16, 2026",
                    }
                ],
                "letter": "To: privacy@acme.com\n\nPlease provide my data.",
            }
        ],
        "registry": {"registered": False, "metrics": {}, "soldTo": []},
    }
    pdf = build_lookup_pdf(result)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 1000
