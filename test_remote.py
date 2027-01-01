"""Remote mode tests against a local HTTP stub of the Data Boar API."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from mcp.client import Client
from server import boar_get, make_server

KEY = "test-key"


class Stub(BaseHTTPRequestHandler):
    def do_GET(self):
        finding = {"id": 1, "sensitivity_level": "HIGH", "pattern_detected": "CPF",
                   "path": "/home/maria", "file_name": "maria.pdf"}
        routes = {
            "/status": {"running": False, "current_session_id": "s1", "findings_count": 60,
                        "license": {"customer_name": "secret"}},
            "/findings": {"session_id": "s1", "findings": [finding] * 60},
            "/findings/session_old": {"session_id": "session_old", "findings": [finding]},
        }
        code = 200 if self.path in routes else 404
        if self.headers.get("X-API-Key") != KEY:
            code = 401
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps(routes.get(self.path, {})).encode())

    def log_message(self, *args):
        pass


@pytest.fixture(autouse=True)
def boar(monkeypatch):
    httpd = HTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    monkeypatch.setenv("BOAR_BASE_URL", f"http://127.0.0.1:{httpd.server_port}")
    monkeypatch.setenv("BOAR_API_KEY", KEY)
    yield
    httpd.shutdown()
    httpd.server_close()


async def read(session_id):
    async with Client(make_server()) as client:
        return (await client.read_resource(f"boar://findings/{session_id}")).contents[0].text


async def test_status_is_minimal():
    async with Client(make_server()) as client:
        result = await client.call_tool("get_scan_status", {})
    assert not result.is_error
    assert json.loads(result.content[0].text) == {
        "running": False, "current_session_id": "s1", "findings_count": 60}


async def test_status_of_another_session_is_an_error():
    async with Client(make_server()) as client:
        assert (await client.call_tool("get_scan_status", {"session_id": "other"})).is_error


async def test_findings_are_capped_and_hide_locations():
    text = await read("latest")
    assert "maria" not in text
    assert text.count("ml_confidence") == 50


async def test_session_prefix_reads_that_session():
    assert "session_old" in await read("session_old")


@pytest.mark.parametrize("session_id", ["session_missing", "bad.id"])
async def test_bad_session_is_an_error(session_id):
    with pytest.raises(Exception):
        await read(session_id)


async def test_wrong_key_is_an_error(monkeypatch):
    monkeypatch.setenv("BOAR_API_KEY", "wrong")
    async with Client(make_server()) as client:
        result = await client.call_tool("get_scan_status", {})
    assert result.is_error
    assert "wrong" not in result.content[0].text


async def test_key_is_not_sent_over_plain_http(monkeypatch):
    monkeypatch.setenv("BOAR_BASE_URL", "http://boar.example")
    with pytest.raises(ValueError, match="requires https"):
        await boar_get("/status")
