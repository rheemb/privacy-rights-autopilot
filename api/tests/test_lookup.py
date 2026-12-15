from app.lookup.crawler import Link, Page
from app.lookup.extract import extract_requests, find_sentence
from app.lookup.letters import build_letter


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
