import asyncio
import json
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


class FakeWebSocket:
    def __init__(self):
        self.messages = []
        self.sent_commands = []
        self.closed = False
        self.page_session = "mock-page-session"

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        self.closed = True
        return False

    async def send(self, raw_message):
        command = json.loads(raw_message)
        self.sent_commands.append(command)

        method = command["method"]
        command_id = command["id"]
        session_id = command.get("sessionId")

        # These are asynchronous responses to intercepted requests.
        if method in {"Fetch.continueRequest", "Fetch.failRequest"}:
            return

        if method == "Target.getTargets":
            result = {
                "targetInfos": [
                    {"targetId": "mock-target", "type": "page"}
                ]
            }

        elif method == "Target.attachToTarget":
            result = {"sessionId": self.page_session}

        elif method == "Page.navigate":
            self.messages.extend(
                [
                    {
                        "method": "Fetch.requestPaused",
                        "sessionId": self.page_session,
                        "params": {
                            "requestId": "public-request",
                            "request": {
                                "url": "https://public.example/script.js"
                            },
                        },
                    },
                    {
                        "method": "Fetch.requestPaused",
                        "sessionId": self.page_session,
                        "params": {
                            "requestId": "private-request",
                            "request": {
                                "url": "http://127.0.0.1/private"
                            },
                        },
                    },
                    {
                        "method": "Network.responseReceived",
                        "sessionId": self.page_session,
                        "params": {
                            "type": "Document",
                            "response": {"status": 200},
                        },
                    },
                ]
            )
            result = {}

        elif method == "Runtime.evaluate":
            result = {
                "result": {
                    "value": json.dumps(
                        {
                            "title": "Example Domain",
                            "text": "Example page content loaded successfully.",
                            "readyState": "complete",
                        }
                    )
                }
            }

        else:
            result = {}

        self.messages.append(
            {
                "id": command_id,
                "result": result,
            }
        )

    async def recv(self):
        if not self.messages:
            raise RuntimeError("Unexpected CDP receive with no queued message")

        return json.dumps(self.messages.pop(0))


def test_browser_navigation_and_request_security(monkeypatch):
    import websockets

    fake_ws = FakeWebSocket()
    session_calls = []
    session_closed = []

    @contextmanager
    def fake_browser_session(region, name=None):
        session_calls.append((region, name))

        try:
            yield SimpleNamespace(
                generate_ws_headers=lambda: (
                    "wss://browser.example/session",
                    {"Authorization": "mock-token"},
                )
            )
        finally:
            session_closed.append(True)

    def fake_connect(websocket_url, **kwargs):
        assert websocket_url == "wss://browser.example/session"
        assert kwargs["additional_headers"] == {
            "Authorization": "mock-token"
        }
        assert kwargs["open_timeout"] == 30
        assert kwargs["proxy"] is None
        return fake_ws

    def fake_url_validator(url):
        return url.startswith("https://public.example/")

    monkeypatch.setattr(main, "browser_session", fake_browser_session)
    monkeypatch.setattr(websockets, "connect", fake_connect)
    monkeypatch.setattr(main, "_is_public_https_url", fake_url_validator)

    result = asyncio.run(
        main.browse_website._tool_func(
            url="https://public.example/"
        )
    )

    assert "Page title: Example Domain" in result
    assert "HTTP status: 200" in result
    assert "Example page content loaded successfully." in result

    assert len(session_calls) == 1
    assert session_calls[0][0] == main.REGION
    assert session_calls[0][1].startswith("support-")

    # Request interception must be enabled before navigation.
    methods = [
        command["method"]
        for command in fake_ws.sent_commands
    ]
    assert methods.index("Fetch.enable") < methods.index("Page.navigate")

    # Public HTTPS requests continue; unsafe requests fail closed.
    continue_commands = [
        command
        for command in fake_ws.sent_commands
        if command["method"] == "Fetch.continueRequest"
    ]
    fail_commands = [
        command
        for command in fake_ws.sent_commands
        if command["method"] == "Fetch.failRequest"
    ]

    assert any(
        command["params"]["requestId"] == "public-request"
        for command in continue_commands
    )
    assert any(
        command["params"]["requestId"] == "private-request"
        and command["params"]["errorReason"] == "BlockedByClient"
        for command in fail_commands
    )

    assert fake_ws.closed is True
    assert session_closed == [True]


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
        main.browse_website._tool_func(
            url="http://127.0.0.1/admin"
        )
    )

    assert "access denied" in result.lower()
    assert "https" in result.lower()
    assert browser_calls == []
