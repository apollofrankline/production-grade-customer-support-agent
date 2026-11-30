import asyncio
import json
import sys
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
        assert main._is_public_https_url(
            f"https://[{address}]/"
            if ":" in address
            else f"https://{address}/"
        ) is False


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
    """Small asynchronous WebSocket simulator for CDP testing."""

    def __init__(self):
        self.incoming = asyncio.Queue()
        self.sent_messages = []
        self.closed = False

    def __aiter__(self):
        return self

    async def __anext__(self):
        message = await self.incoming.get()

        if message is None:
            raise StopAsyncIteration

        return json.dumps(message)

    async def send(self, raw_message):
        command = json.loads(raw_message)
        self.sent_messages.append(command)

        command_id = command["id"]
        method = command["method"]

        if method == "Target.getTargets":
            result = {
                "targetInfos": [
                    {
                        "targetId": "page-1",
                        "type": "page",
                    }
                ]
            }

        elif method == "Target.attachToTarget":
            result = {"sessionId": "session-1"}

        elif method == "Runtime.evaluate":
            expression = command.get("params", {}).get("expression", "")

            if "document.title" in expression:
                result = {
                    "result": {
                        "value": {
                            "title": "Example Domain",
                            "text": "Example page content loaded successfully.",
                        }
                    }
                }
            else:
                result = {
                    "result": {
                        "value": "complete",
                    }
                }

        else:
            result = {}

        await self.incoming.put({
            "id": command_id,
            "result": result,
        })

        if method == "Page.navigate":
            await self.incoming.put({
                "method": "Fetch.requestPaused",
                "sessionId": "session-1",
                "params": {
                    "requestId": "request-public",
                    "request": {
                        "url": "https://public.example/script.js",
                    },
                },
            })

            await self.incoming.put({
                "method": "Fetch.requestPaused",
                "sessionId": "session-1",
                "params": {
                    "requestId": "request-private",
                    "request": {
                        "url": "http://127.0.0.1/private",
                    },
                },
            })

            await self.incoming.put({
                "method": "Page.domContentEventFired",
                "sessionId": "session-1",
                "params": {},
            })

    async def close(self):
        self.closed = True
        await self.incoming.put(None)


class FakeWebSocketConnection:
    def __init__(self, websocket):
        self.websocket = websocket

    async def __aenter__(self):
        return self.websocket

    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.websocket.close()
        return False


def test_browser_cdp_navigation_and_request_security(monkeypatch):
    websocket = FakeWebSocket()
    browser_session_calls = []

    @contextmanager
    def fake_browser_session(region):
        browser_session_calls.append(region)

        yield SimpleNamespace(
            generate_ws_headers=lambda: (
                "wss://browser.example/session",
                {"Authorization": "mock-token"},
            )
        )

    def fake_connect(*args, **kwargs):
        assert args[0] == "wss://browser.example/session"
        assert kwargs["additional_headers"] == {
            "Authorization": "mock-token"
        }
        return FakeWebSocketConnection(websocket)

    monkeypatch.setattr(main, "browser_session", fake_browser_session)

    monkeypatch.setattr(
        main,
        "_is_public_https_url",
        lambda url: url.startswith("https://public.example/"),
    )

    monkeypatch.setitem(
        sys.modules,
        "websockets",
        SimpleNamespace(connect=fake_connect),
    )

    result = asyncio.run(
        main.browse_website._tool_func(
            url="https://public.example/"
        )
    )

    assert "Page title: Example Domain" in result
    assert "Example page content loaded successfully." in result

    methods = [
        message["method"]
        for message in websocket.sent_messages
    ]

    assert "Target.getTargets" in methods
    assert "Target.attachToTarget" in methods
    assert "Page.enable" in methods
    assert "Runtime.enable" in methods
    assert "Fetch.enable" in methods
    assert "Page.navigate" in methods
    assert "Runtime.evaluate" in methods

    continued_requests = [
        message["params"]["requestId"]
        for message in websocket.sent_messages
        if message["method"] == "Fetch.continueRequest"
    ]

    blocked_requests = [
        message["params"]["requestId"]
        for message in websocket.sent_messages
        if message["method"] == "Fetch.failRequest"
    ]

    assert "request-public" in continued_requests
    assert "request-private" in blocked_requests

    blocked_command = next(
        message
        for message in websocket.sent_messages
        if message["method"] == "Fetch.failRequest"
    )

    assert blocked_command["params"]["errorReason"] == "BlockedByClient"

    assert browser_session_calls == [main.REGION]
    assert websocket.closed is True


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

    assert result.startswith("Blocked URL.")
    assert browser_calls == []
