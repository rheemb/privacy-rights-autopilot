from app.lookup.crawler import Link, Page, second_hop_candidates
from app.lookup.extract import REQUEST_TERMS, apply_conflicts, extract_requests, find_sentence, merge_saved_requests
from app.lookup.letters import build_letter
from app.lookup.llm import merge_llm_candidates


def make_page() -> Page:
    text = (
        "Privacy Policy. You may submit a request to know by emailing privacy@acme.com. "
        "To request deletion, use our online request form. "
        "California residents may opt out of the sale of personal information through Your Privacy Choices."
    )
    return Page(
        url="https://acme.com/privacy-policy",
        final_url="https://acme.com/privacy-policy",
        status=200,
        content_type="text/html",
        title="Privacy Policy",
        text=text,
        links=[
            Link(url="https://acme.com/your-privacy-choices", text="Your Privacy Choices", score=8),
            Link(url="https://acme.com/request", text="Submit a privacy request", score=6),
        ],
        emails=["privacy@acme.com"],
    )


def test_extract_requests_verified_and_unverified():
    page = make_page()
    results = extract_requests([page], "acme.com", ["know", "delete", "optout", "correct"], "CA", "Dec 15, 2026")
    by_type = {r["type"]: r for r in results}

    assert by_type["know"]["status"] == "verified"
    assert by_type["know"]["routeType"] == "email"
    assert by_type["know"]["routeValue"] == "privacy@acme.com"
    assert by_type["know"]["evidence"][0]["quote"] in page.text

    assert by_type["delete"]["status"] == "verified"
    assert by_type["delete"]["routeType"] == "web_form"
    assert by_type["delete"]["routeValue"] == "https://acme.com/request"

    assert by_type["optout"]["status"] == "verified"
    assert by_type["optout"]["routeType"] == "toggle"
    assert by_type["optout"]["routeValue"] == "https://acme.com/your-privacy-choices"

    assert by_type["correct"]["status"] == "unverified"
    assert by_type["correct"]["routeType"] == "none"
    assert by_type["correct"]["officialPrivacyPage"] == "https://acme.com/privacy-policy"


def test_find_sentence_is_verbatim_substring():
    text = make_page().text
    quote = find_sentence(text, ["request to know"])
    assert quote is not None
    assert quote in text
    assert "request to know" in quote.lower()


def test_letter_templates():
    ca = build_letter("know", "CA", "acme.com", route_email="privacy@acme.com")
    assert "To: privacy@acme.com" in ca
    assert "10 business days" in ca
    assert "[Full name]" in ca
    eu = build_letter("delete", "EU", "acme.com")
    assert "one month" in eu
    assert "Article 17" in eu


def test_explicit_know_term_does_not_recommend_unrelated_mailbox():
    page = Page(
        url="https://acme.com/privacy",
        final_url="https://acme.com/privacy",
        status=200,
        content_type="text/html",
        title="Privacy Policy",
        text="You have the right to know what personal information we collect. For media inquiries, contact press@acme.com.",
        links=[],
        emails=["press@acme.com"],
    )
    results = extract_requests([page], "acme.com", ["know"], "CA", "Dec 16, 2026")
    assert results[0]["status"] == "unverified"


def test_pick_email_prefers_privacy_mailbox_across_pages():
    home = Page(
        url="https://acme.com",
        final_url="https://acme.com",
        status=200,
        content_type="text/html",
        title="Home",
        text="Media inquiries: press@acme.com",
        emails=["press@acme.com"],
    )
    policy = Page(
        url="https://acme.com/privacy",
        final_url="https://acme.com/privacy",
        status=200,
        content_type="text/html",
        title="Privacy Policy",
        text="Contact privacy@acme.com for privacy requests.",
        emails=["privacy@acme.com"],
    )
    results = extract_requests([home, policy], "acme.com", ["know"], "CA", "Dec 16, 2026")
    assert results[0]["status"] == "verified"
    assert results[0]["routeValue"] == "privacy@acme.com"


def test_privacy_mailbox_allows_globalprivacy_prefix():
    page = Page(
        url="https://walmart.com/privacy",
        final_url="https://walmart.com/privacy",
        status=200,
        content_type="text/html",
        title="Privacy Policy",
        text="You have the right to know what personal information we collect. Contact globalprivacy@wal-mart.com.",
        links=[],
        emails=["globalprivacy@wal-mart.com"],
    )
    results = extract_requests([page], "walmart.com", ["know"], "CA", "Dec 16, 2026")
    assert results[0]["status"] == "verified"
    assert results[0]["routeValue"] == "globalprivacy@wal-mart.com"


def test_conflict_between_company_statement_and_registry_sale():
    page = Page(
        url="https://acme.com/privacy",
        final_url="https://acme.com/privacy",
        status=200,
        content_type="text/html",
        title="Privacy Policy",
        text="We do not sell personal information. California residents may opt out through Your Privacy Choices.",
        links=[Link(url="https://acme.com/choices", text="Your Privacy Choices", score=8)],
    )
    requests = extract_requests([page], "acme.com", ["optout"], "CA", "Dec 16, 2026")
    assert requests[0]["status"] == "verified"
    registry = {"registered": True, "soldTo": ["GenAI developer"]}
    requests = apply_conflicts(requests, [page], registry, "Dec 16, 2026")
    assert requests[0]["status"] == "conflict"
    assert requests[0]["routeType"] == "none"
    assert "letter" not in requests[0]
    assert "GenAI developer" in requests[0]["conflictNote"]
    assert requests[0]["officialPrivacyPage"] == "https://acme.com/privacy"


def test_saved_result_used_only_for_unverified_live_request():
    live = [
        {"type": "know", "status": "unverified", "routeType": "none"},
        {"type": "optout", "status": "verified", "routeType": "toggle", "routeValue": "https://acme.com/choices"},
    ]
    previous = {
        "checkedAt": "Dec 10, 2026",
        "requests": [
            {"type": "know", "status": "verified", "routeType": "email", "routeValue": "privacy@acme.com"},
            {"type": "optout", "status": "verified", "routeType": "toggle", "routeValue": "https://old.example/choices"},
        ],
    }
    merged, saved_any = merge_saved_requests(live, previous)
    assert saved_any is True
    by_type = {r["type"]: r for r in merged}
    assert by_type["know"]["saved"] is True
    assert by_type["know"]["savedCheckedAt"] == "Dec 10, 2026"
    # Live verified route wins over the older saved route.
    assert "saved" not in by_type["optout"]
    assert by_type["optout"]["routeValue"] == "https://acme.com/choices"


def test_llm_candidates_must_quote_source_verbatim():
    page = Page(
        url="https://acme.com/privacy",
        final_url="https://acme.com/privacy",
        status=200,
        content_type="text/html",
        title="Privacy Policy",
        text="You may request access by emailing privacy@acme.com.",
        links=[],
        emails=["privacy@acme.com"],
    )
    deterministic = [{"type": "know", "label": "Right to know", "status": "unverified", "routeType": "none", "confidence": "low", "evidence": []}]
    good = {
        "request_type": "know",
        "route_type": "email",
        "route_value": "privacy@acme.com",
        "evidence_quote": "You may request access by emailing privacy@acme.com.",
        "confidence": "high",
    }
    bad = {**good, "evidence_quote": "Email us at totally-made-up@acme.com for access."}
    merged_bad = merge_llm_candidates(deterministic, [bad], [page], ["know"], "CA", "acme.com", "Dec 16, 2026")
    assert merged_bad[0]["status"] == "unverified"
    merged_good = merge_llm_candidates(deterministic, [good], [page], ["know"], "CA", "acme.com", "Dec 16, 2026")
    assert merged_good[0]["status"] == "verified"
    assert merged_good[0]["routeValue"] == "privacy@acme.com"
    assert merged_good[0]["llmAssisted"] is True


def test_second_hop_follows_hub_links_but_skips_seen_low_score_and_pdfs():
    home = Page(url="https://acme.com", final_url="https://acme.com", status=200, content_type="text/html")
    hub = Page(
        url="https://acme.com/privacy-hub",
        final_url="https://acme.com/privacy-hub",
        status=200,
        content_type="text/html",
        links=[
            Link(url="https://acme.com/privacy-hub/choices", text="Your Privacy Choices", score=13),
            Link(url="https://acme.com/privacy-hub/notice", text="Privacy Notice", score=7),
            Link(url="https://acme.com/privacy-hub/form.pdf", text="Privacy Request Form PDF", score=7),
            Link(url="https://acme.com/privacy-hub/legal", text="Legal", score=3),
            Link(url="https://acme.com/privacy-hub/seen", text="Privacy Policy", score=7),
        ],
    )
    seen = {"https://acme.com/privacy-hub/seen"}
    picked = second_hop_candidates([home, hub], seen, limit=4)
    assert picked == ["https://acme.com/privacy-hub/choices", "https://acme.com/privacy-hub/notice"]
    assert "https://acme.com/privacy-hub/choices" in seen
    # The homepage is not used as a second-hop source.
    assert second_hop_candidates([hub], set(), limit=4) == []


def test_right_to_request_deletion_is_not_evidence_for_right_to_know():
    text = (
        "Right to Request Deletion: you may request that we delete any Personal Information about you. "
        "Right to Request Correction: you may request that we correct inaccurate Personal Information. "
        "Right to Know: you may request that we provide the information we collected about you. "
        "Contact privacy@acme.com."
    )
    quote = find_sentence(text, REQUEST_TERMS["know"])
    assert quote is not None
    assert quote.startswith("Right to Know:")
