import asyncio
from contextlib import contextmanager
from types import SimpleNamespace

import main


def test_rejects_unsafe_urls():
    unsafe_urls = [
        "http://example.com",
        "ftp://example.com",
        "https://localhost",
        "https://localhost.localdomain",
        "https://127.0.0.1",
        "https://10.0.0.1",
        "https://192.168.1.1",
        "https://169.254.169.254/latest/meta-data/",
        "https://example.com:8443",
        "https://user:password@example.com",
        "example.com",
        "",
    ]

    for url in unsafe_urls:
        assert main._is_public_https_url(url) is False, url


def test_rejects_overlong_urls():
    url = "https://example.com/" + ("a" * 2050)
    assert main._is_public_https_url(url) is False


def test_accepts_public_ip_url():
    assert main._is_public_https_url("https://8.8.8.8/") is True


def test_rejects_non_global_ip_addresses():
    for address in [
        "127.0.0.1",
        "10.0.0.1",
        "172.16.0.1",
        "192.168.1.1",
        "169.254.169.254",
        "::1",
        "fc00::1",
    ]:
        url = (
            f"https://[{address}]/"
            if ":" in address
            else f"https://{address}/"
        )
        assert main._is_public_https_url(url) is False


def test_accepts_public_dns_resolution(monkeypatch):
    monkeypatch.setattr(
        main.socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (2, 1, 6, "", ("93.184.216.34", 443))
        ],
    )

    assert main._is_public_https_url("https://example.com/") is True


def test_rejects_dns_resolution_containing_private_address(monkeypatch):
    monkeypatch.setattr(
        main.socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (2, 1, 6, "", ("93.184.216.34", 443)),
            (2, 1, 6, "", ("127.0.0.1", 443)),
        ],
    )

    assert main._is_public_https_url("https://example.com/") is False


def test_rejects_dns_resolution_errors(monkeypatch):
    def fail_resolution(*args, **kwargs):
        raise OSError("DNS resolution failed")

    monkeypatch.setattr(main.socket, "getaddrinfo", fail_resolution)

    assert main._is_public_https_url("https://example.com/") is False


class FakeRoute:
    def __init__(self, url):
        self.request = SimpleNamespace(url=url)
        self.continued = False
        self.aborted = False
        self.abort_reason = None

    async def continue_(self):
        self.continued = True

    async def abort(self, reason):
        self.aborted = True
        self.abort_reason = reason


class FakePage:
    async def goto(self, url, **kwargs):
        assert url == "https://public.example/"
        assert kwargs["wait_until"] == "domcontentloaded"
        assert kwargs["timeout"] == 30000
        return SimpleNamespace(status=200)

    async def title(self):
        return "Example Domain"

    def locator(self, selector):
        assert selector == "body"
        return self

    async def inner_text(self, **kwargs):
        assert kwargs["timeout"] == 15000
        return "Example page content loaded successfully."


class FakeBrowserContext:
    def __init__(self):
        self.pages = [FakePage()]
        self.route_handler = None

    async def route(self, pattern, handler):
        assert pattern == "**/*"
        self.route_handler = handler


class FakeBrowser:
    def __init__(self):
        self.contexts = [FakeBrowserContext()]
        self.closed = False

    async def close(self):
        self.closed = True


class FakePlaywrightContext:
    def __init__(self, browser):
        self.browser = browser

    async def __aenter__(self):
        chromium = SimpleNamespace(connect_over_cdp=self.connect)
        return SimpleNamespace(chromium=chromium)

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False

    async def connect(self, websocket_url, **kwargs):
        assert websocket_url == "wss://browser.example/session"
        assert kwargs["headers"] == {"Authorization": "mock-token"}
        assert kwargs["timeout"] == 30000
        return self.browser


def test_browser_navigation_and_request_security(monkeypatch):
    browser = FakeBrowser()
    session_calls = []
    routes = []

    @contextmanager
    def fake_browser_session(region, name=None):
        session_calls.append((region, name))

        yield SimpleNamespace(
            generate_ws_headers=lambda: (
                "wss://browser.example/session",
                {"Authorization": "mock-token"},
            )
        )

    def fake_async_playwright():
        return FakePlaywrightContext(browser)

    def fake_url_validator(url):
        return url.startswith("https://public.example/")

    monkeypatch.setattr(main, "browser_session", fake_browser_session)
    monkeypatch.setattr(main, "async_playwright", fake_async_playwright)
    monkeypatch.setattr(main, "_is_public_https_url", fake_url_validator)

    original_route = FakeBrowserContext.route

    async def capture_route(context, pattern, handler):
        await original_route(context, pattern, handler)
        routes.append(handler)

    monkeypatch.setattr(FakeBrowserContext, "route", capture_route)

    result = asyncio.run(
        main.browse_website._tool_func(url="https://public.example/")
    )

    assert "Page title: Example Domain" in result
    assert "HTTP status: 200" in result
    assert "Example page content loaded successfully." in result

    assert len(session_calls) == 1
    assert session_calls[0][0] == main.REGION
    assert session_calls[0][1].startswith("support-")

    assert len(routes) == 1

    public_route = FakeRoute("https://public.example/script.js")
    private_route = FakeRoute("http://127.0.0.1/private")

    async def verify_request_guard():
        await routes[0](public_route)
        await routes[0](private_route)

    asyncio.run(verify_request_guard())

    assert public_route.continued is True
    assert public_route.aborted is False

    assert private_route.aborted is True
    assert private_route.abort_reason == "blockedbyclient"
    assert private_route.continued is False

    assert browser.closed is True


def test_unsafe_initial_url_never_opens_browser(monkeypatch):
    browser_calls = []

    def forbidden_browser_session(*args, **kwargs):
        browser_calls.append((args, kwargs))
        raise AssertionError("Browser session must not be opened")

    monkeypatch.setattr(
        main,
        "browser_session",
        forbidden_browser_session,
    )

    result = asyncio.run(
        main.browse_website._tool_func(url="http://127.0.0.1/admin")
    )

    assert "access denied" in result.lower()
    assert "https" in result.lower()
    assert browser_calls == []
