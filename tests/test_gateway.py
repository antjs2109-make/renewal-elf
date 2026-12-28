from __future__ import annotations

import io
import json
import urllib.error

import pytest

from renewal_elf import connectors, gateway as gw
from renewal_elf.gateway import (
    ConnectorNotFound,
    GatewayError,
    LiveGateway,
    LocalGateway,
    find_connection,
    gateway_base_url,
    make_gateway,
)


class _FakeResp:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_local_gateway_records_call_and_returns_deterministic_ids(tmp_path):
    g = LocalGateway(tmp_path)
    r1 = g.call("POST", "http://sprite.internal/v1/gateway/agentmail/conn_local/v0/inboxes/x@a/messages/send", {"a": 1})
    r2 = g.call("POST", "http://sprite.internal/v1/gateway/agentmail/conn_local/v0/inboxes/x@a/messages/send", {"a": 2})
    assert r1 == {"message_id": "local-msg-0001", "thread_id": "local-thr-0001"}
    assert r2["message_id"] == "local-msg-0002"
    calls = g.recorded_calls()
    assert len(calls) == 2
    assert calls[0]["simulated"] is True
    assert calls[0]["json"] == {"a": 1}
    # no headers are stored — there is no credential to leak
    assert "headers" not in calls[0]


def test_local_gateway_issue_response_shape(tmp_path):
    g = LocalGateway(tmp_path)
    r = g.call("POST", "http://sprite.internal/v1/gateway/github/conn_local/repos/o/r/issues", {"title": "t"})
    assert r["number"] == 101
    assert r["html_url"].endswith("/issues/101")


def test_live_gateway_sends_no_authorization_header(monkeypatch):
    seen = {}

    def fake_urlopen(req, timeout=30):
        seen["url"] = req.full_url
        seen["method"] = req.get_method()
        seen["headers"] = {k.lower(): v for k, v in req.header_items()}
        seen["data"] = req.data
        return _FakeResp(json.dumps({"message_id": "m1"}).encode())

    monkeypatch.setattr(gw.urllib.request, "urlopen", fake_urlopen)
    g = LiveGateway()
    out = g.call("POST", "http://sprite.internal/v1/gateway/agentmail/c1/v0/inboxes/x/messages/send", {"to": "a"})
    assert out == {"message_id": "m1"}
    assert seen["method"] == "POST"
    assert seen["headers"].get("content-type") == "application/json"
    assert "authorization" not in seen["headers"]
    assert json.loads(seen["data"].decode()) == {"to": "a"}


def test_live_gateway_http_error_raises_gateway_error(monkeypatch):
    def fake_urlopen(req, timeout=30):
        raise urllib.error.HTTPError(req.full_url, 403, "forbidden", {}, io.BytesIO(b"endpoint not allowed"))

    monkeypatch.setattr(gw.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(GatewayError) as exc:
        LiveGateway().call("POST", "http://sprite.internal/v1/gateway/agentmail/c1/x", {})
    assert "403" in str(exc.value)


def test_find_connection_and_base_url():
    listing = {
        "connections": [{"provider": "github", "gateway_base_url": "http://g/github/c1"}],
        "restricted": [{"provider": "agentmail", "gateway_base_url": "http://g/agentmail/c2", "access_reason": "denied"}],
    }
    assert find_connection(listing, "github")["provider"] == "github"
    assert gateway_base_url(listing, "github") == "http://g/github/c1"
    assert gateway_base_url(listing, "agentmail") == "http://g/agentmail/c2"
    assert gateway_base_url(listing, "slack") is None
    assert gateway_base_url(None, "github") is None


def test_resolve_connector_local_returns_sprites_url_shape(tmp_path):
    base = connectors.resolve_connector_base(LocalGateway(tmp_path), "agentmail")
    assert base == "http://sprite.internal/v1/gateway/agentmail/conn_local"


def test_resolve_connector_live_found(monkeypatch):
    listing = {"connections": [{"provider": "agentmail", "gateway_base_url": "http://sprite.internal/v1/gateway/agentmail/conn_abc"}]}
    monkeypatch.setattr(LiveGateway, "list_gateway", lambda self: listing)
    assert connectors.resolve_connector_base(LiveGateway(), "agentmail").endswith("/agentmail/conn_abc")


def test_resolve_connector_live_missing_raises_with_hint(monkeypatch):
    monkeypatch.setattr(LiveGateway, "list_gateway", lambda self: {"connections": [], "available": []})
    with pytest.raises(ConnectorNotFound) as exc:
        connectors.resolve_connector_base(LiveGateway(), "agentmail")
    assert "sprite-env connectors find agentmail" in str(exc.value)


def test_resolve_connector_restricted_explains(monkeypatch):
    listing = {"connections": [], "restricted": [{"provider": "agentmail", "access_reason": "name prefix mismatch"}]}
    monkeypatch.setattr(LiveGateway, "list_gateway", lambda self: listing)
    with pytest.raises(ConnectorNotFound) as exc:
        connectors.resolve_connector_base(LiveGateway(), "agentmail")
    assert "name prefix mismatch" in str(exc.value)


def test_make_gateway_auto_falls_back_to_local_when_no_sprite_gateway(tmp_path, monkeypatch):
    monkeypatch.setattr(LiveGateway, "list_gateway", lambda self: None)
    g = make_gateway("auto", tmp_path)
    assert isinstance(g, LocalGateway) and g.simulated is True


def test_make_gateway_auto_uses_live_when_gateway_answers(tmp_path, monkeypatch):
    monkeypatch.setattr(LiveGateway, "list_gateway", lambda self: {"connections": []})
    g = make_gateway("auto", tmp_path)
    assert isinstance(g, LiveGateway) and g.simulated is False


def test_agentmail_send_builds_expected_url_and_body(tmp_path):
    g = LocalGateway(tmp_path)
    r = connectors.agentmail_send(g, "http://sprite.internal/v1/gateway/agentmail/c1", "elf@agentmail.to", "me@example.com", "제목", "본문")
    assert r["message_id"] == "local-msg-0001"
    call = g.recorded_calls()[0]
    assert call["url"] == "http://sprite.internal/v1/gateway/agentmail/c1/v0/inboxes/elf@agentmail.to/messages/send"
    assert call["json"] == {"to": "me@example.com", "subject": "제목", "text": "본문"}


def test_github_issue_requires_repo(tmp_path):
    g = LocalGateway(tmp_path)
    with pytest.raises(GatewayError):
        connectors.github_create_issue(g, "http://x", "", "t", "b")
