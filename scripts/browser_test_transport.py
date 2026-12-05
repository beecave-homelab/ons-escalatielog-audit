"""Load explicitly named browser-test documents over file or private loopback HTTP."""

import os
import re
import tempfile
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, urlsplit
from uuid import uuid4
from weakref import WeakKeyDictionary

from playwright.sync_api import Error

TRANSPORT_ENV = "AUDIT_TEST_TRANSPORT"
POLICY_BLOCK = re.compile(r"\bnet::ERR_BLOCKED_BY_ADMINISTRATOR\b")
DOCUMENT_TYPES = {".html": "text/html; charset=utf-8", ".svg": "image/svg+xml"}
ROOT = Path(__file__).resolve().parents[1]
APP_DOCUMENTS = {"escalatielog-audit-webui.html", "escalatielog-audit-rondleiding.html"}


class LoopbackDocuments:
    """Serve explicitly registered bytes; never map an HTTP URL to the filesystem."""

    def __init__(self):
        self.documents = {}
        self.server = None
        self.thread = None

    def __enter__(self):
        documents = self.documents

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                entry = documents.get(self.path)
                if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                    entry = None
                if entry is None:
                    self.send_error(404)
                    return
                content, kind = entry
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(content)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(content)

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(
            target=self.server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()
        self.documents.clear()

    def register(self, path):
        path = path.resolve(strict=True)
        suffix = path.suffix.lower()
        kind = DOCUMENT_TYPES.get(suffix)
        if not kind or not path.is_file():
            raise ValueError(f"Geen toegestaan HTML- of SVG-testdocument: {path.name}")
        if path.is_relative_to(ROOT):
            rel = path.relative_to(ROOT)
            if rel.parts[0] in {"escalatielogs", "exports", "to-do"} or (
                suffix == ".html" and rel.as_posix() not in APP_DOCUMENTS
            ):
                raise ValueError(f"Testserver mag dit projectbestand niet aanbieden: {rel}")
        route = f"/{uuid4().hex}/{path.name}"
        route = quote(route)
        self.documents[route] = (path.read_bytes(), kind)
        return f"http://127.0.0.1:{self.server.server_port}{route}"

    def revoke(self, url):
        self.documents.pop(urlsplit(url).path, None)


def select_transport(mode, browser):
    """Probe only the recognized policy error. Other errors remain errors."""
    if mode == "http":
        return "http", "expliciet gekozen; openen via file:// is niet getest"
    with tempfile.TemporaryDirectory(prefix="audit-transport-") as directory:
        path = Path(directory) / "probe.html"
        path.write_text("<!doctype html><title>Audit testtransport</title>", encoding="utf-8")
        page = browser.new_page()
        try:
            url = path.as_uri()
            try:
                page.goto(url, wait_until="load", timeout=10_000)
            except Error as error:
                if not POLICY_BLOCK.search(error.message):
                    raise RuntimeError(
                        f"De file://-controle is mislukt: {error.message}"
                    ) from error
                if mode == "file":
                    raise RuntimeError(
                        "De gekozen browser blokkeert file:// via beleid."
                    ) from error
                return "http", "file:// geblokkeerd door browserbeleid; offline route niet getest"
            if page.url != url or page.title() != "Audit testtransport":
                raise RuntimeError(
                    "De file://-controle heeft het synthetische document niet geladen."
                )
        finally:
            page.close()
    return "file", "het synthetische file://-proefdocument is geladen"


class BrowserTestTransport:
    def __init__(self):
        self.mode = os.environ.get(TRANSPORT_ENV, "auto")
        if self.mode not in {"auto", "file", "http"}:
            raise ValueError(f"{TRANSPORT_ENV} moet auto, file of http zijn.")
        self.selected = None
        self.reason = None
        self.server = None
        self.expected = WeakKeyDictionary()
        self.urls = WeakKeyDictionary()
        self._close_callbacks = WeakKeyDictionary()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.server is not None:
            self.server.__exit__()

    def choose(self, browser):
        if self.selected is None:
            self.selected, self.reason = select_transport(self.mode, browser)
        return self.selected

    @contextmanager
    def allow_navigation(self, page, url):
        self.expected[page] = url
        try:
            yield
        finally:
            self.expected.pop(page, None)

    def is_expected(self, page, request):
        if self.expected.get(page) != request.url or request.method != "GET":
            return False
        if (
            request.resource_type != "document"
            or not request.is_navigation_request()
            or request.redirected_from is not None
            or request.frame != page.main_frame
        ):
            return False
        self.expected.pop(page, None)
        return True

    def navigate(self, page, path, **kwargs):
        path = Path(path).resolve(strict=True)
        selected = self.choose(page.context.browser)
        if selected == "http":
            if self.server is None:
                self.server = LoopbackDocuments().__enter__()
            old_url = self.urls.pop(page, None)
            if old_url is not None:
                self.server.revoke(old_url)
                page.remove_listener("close", self._close_callbacks.pop(page))
            url = self.server.register(path)
            self.urls[page] = url
            self._close_callbacks[page] = lambda _: self.server.revoke(url)
            page.on("close", self._close_callbacks[page])
        else:
            url = path.as_uri()
        with self.allow_navigation(page, url):
            response = page.goto(url, **kwargs)
        if selected == "http" and (
            response is None or response.status != 200 or response.url != url
        ):
            raise RuntimeError(f"Het loopback-testdocument kon niet worden geladen: {path.name}")
        if page.url != url:
            raise RuntimeError(f"Onverwachte navigatie bij openen van testdocument: {path.name}")
        return response

    def reload(self, page, **kwargs):
        with self.allow_navigation(page, page.url):
            return page.reload(**kwargs)
