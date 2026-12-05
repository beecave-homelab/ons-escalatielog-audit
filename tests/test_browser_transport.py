"""Both document routes and failure classes are verified without changing browser policy."""

from types import SimpleNamespace
from unittest.mock import Mock
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

import pytest
from playwright.sync_api import Error, sync_playwright
from test_report_layout import launch_browser

from scripts.browser_test_transport import (
    ROOT,
    TRANSPORT_ENV,
    BrowserTestTransport,
    LoopbackDocuments,
    select_transport,
)


@pytest.mark.parametrize(
    ("mode", "error", "outcome"),
    [
        ("auto", None, "file"),
        ("file", None, "file"),
        ("auto", "net::ERR_BLOCKED_BY_ADMINISTRATOR", "http"),
        ("file", "net::ERR_BLOCKED_BY_ADMINISTRATOR", "browser blokkeert file://"),
        ("auto", "net::ERR_FILE_NOT_FOUND", "controle is mislukt"),
        ("auto", "net::ERR_ACCESS_DENIED", "controle is mislukt"),
    ],
)
def test_probe_only_falls_back_for_known_admin_policy(mode, error, outcome):
    page = Mock()

    def goto(url, **_):
        if error:
            raise Error(error)
        page.url = url

    page.goto.side_effect = goto
    page.title.return_value = "Audit testtransport"
    browser = Mock()
    browser.new_page.return_value = page
    if outcome in {"file", "http"}:
        route, reason = select_transport(mode, browser)
        assert route == outcome
        assert ("niet getest" in reason) == (route == "http")
    else:
        with pytest.raises(RuntimeError, match=outcome):
            select_transport(mode, browser)
    page.close.assert_called_once()


def test_probe_rejects_an_error_page_not_raised_as_an_exception():
    page = Mock(url="chrome-error://chromewebdata/", **{"title.return_value": "Fout"})
    with pytest.raises(RuntimeError, match="synthetische document niet geladen"):
        select_transport("auto", Mock(**{"new_page.return_value": page}))
    page.close.assert_called_once()


def test_invalid_mode_is_configuration_error(monkeypatch):
    monkeypatch.setenv(TRANSPORT_ENV, "typo")
    with pytest.raises(ValueError, match=TRANSPORT_ENV):
        BrowserTestTransport()


def test_server_is_loopback_allowlisted_and_closes_on_exception(tmp_path):
    document = tmp_path / "synthetisch.html"
    document.write_text("<!doctype html><title>Synthetisch</title>", encoding="utf-8")
    secret = tmp_path / "niet-aangeboden.txt"
    secret.write_text("test-only", encoding="utf-8")
    with pytest.raises(RuntimeError, match="moedwillige testfout"), LoopbackDocuments() as server:
        url = server.register(document)
        assert server.server.server_address[0] == "127.0.0.1"
        with urlopen(url, timeout=1) as response:
            assert response.headers["Content-Type"] == "text/html; charset=utf-8"
            assert response.read() == document.read_bytes()
        for other_url in (url.rsplit("/", 1)[0] + "/" + secret.name, url + "?extra"):
            with pytest.raises(HTTPError) as error:
                urlopen(other_url, timeout=1)
            assert error.value.code == 404
        with pytest.raises(ValueError, match="Geen toegestaan"):
            server.register(secret)
        with pytest.raises(ValueError, match="Geen toegestaan"):
            server.register(ROOT / "README.md")
        raise RuntimeError("moedwillige testfout")
    assert server.documents == {}
    assert not server.thread.is_alive()
    with pytest.raises(URLError):
        urlopen(url, timeout=1)


def test_same_loopback_url_is_not_an_exception_for_another_request(monkeypatch, tmp_path):
    monkeypatch.setenv(TRANSPORT_ENV, "http")
    document = tmp_path / "synthetisch.html"
    document.write_text("<!doctype html><title>Synthetisch</title>", encoding="utf-8")
    with sync_playwright() as pw, BrowserTestTransport() as transport:
        browser = launch_browser(pw)
        page = browser.new_page()
        requests = []
        page.on(
            "request",
            lambda request: (
                requests.append(request.url) if not transport.is_expected(page, request) else None
            ),
        )
        response = transport.navigate(page, document)
        assert response.status == 200 and not requests
        assert transport.selected == "http"
        assert "file:// is niet getest" in transport.reason
        assert page.title() == "Synthetisch"
        page.evaluate("async () => { const r = await fetch(location.href); await r.text() }")
        assert requests == [page.url]
        transport.reload(page, wait_until="load")
        assert requests == [page.url]
        # A document request from another frame is not an allowed top-level navigation.
        foreign_frame = SimpleNamespace(
            url=page.url,
            method="GET",
            resource_type="document",
            is_navigation_request=lambda: True,
            redirected_from=None,
            frame=object(),
        )
        with transport.allow_navigation(page, page.url):
            assert not transport.is_expected(page, foreign_frame)
        browser.close()
