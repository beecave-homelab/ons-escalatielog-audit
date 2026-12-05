"""Share the browser-test transport and track unexpected requests."""

from scripts.browser_test_transport import BrowserTestTransport

transport = BrowserTestTransport()
navigate = transport.navigate
reload_document = transport.reload


def observe_requests(page):
    """Exclude only the exact, explicitly initiated document navigation."""
    requests = []

    def observe(request):
        if not transport.is_expected(page, request):
            requests.append(request.url)

    page.on("request", observe)
    return requests
