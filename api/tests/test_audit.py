from app.registry.audit import extract_text_and_signals, is_homepage_url


def test_extract_html_language_signal():
    html = b"""
    <html><body>
      <script>var x = 'do not sell';</script>
      <h1>Privacy</h1>
      <p>California residents may opt out of the sale of personal information.</p>
      <a href="/choices">Your Privacy Choices</a>
    </body></html>
    """
    text, found, snippet = extract_text_and_signals(html, "text/html", "utf-8")
    assert found is True
    assert snippet
    assert "opt out" in snippet.lower() or "privacy choices" in snippet.lower()
    # script contents should be removed before text extraction
    assert "var x" not in text


def test_extract_html_no_signal():
    html = b"<html><body><h1>Welcome</h1><p>We sell widgets.</p></body></html>"
    text, found, snippet = extract_text_and_signals(html, "text/html", "utf-8")
    assert found is False
    assert "Welcome" in text
    assert snippet and "Welcome" in snippet


def test_homepage_url():
    assert is_homepage_url("https://www.acme.com/", "https://acme.com") is True
    assert is_homepage_url("https://acme.com/privacy", "https://acme.com") is False
