from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

from renewal_elf.agent import run_once
from renewal_elf.dashboard import make_server, render_dashboard
from renewal_elf.state import StateStore


def test_dashboard_renders_decisions(elf_home):
    run_once(elf_home)
    html = render_dashboard(elf_home)
    assert "Renewal Elf" in html
    assert "미리내오피스" in html
    assert "ACT" in html and "SILENT" in html and "ASK" in html and "BLOCK" in html
    assert "종을 울린 초안" in html


def test_dashboard_escapes_hostile_vendor_text(elf_home):
    run_once(elf_home)
    store = StateStore(elf_home)
    state = store.load()
    state["requests"]["req-xss"] = {
        "request_id": "req-xss",
        "verdict": "ACT",
        "rule_id": "A1",
        "reason": "<script>alert(1)</script>",
        "vendor": "<img src=x onerror=alert(2)>",
        "state": "drafted",
    }
    state["decisions"].append(
        {"run": 9, "verdict": "ACT", "rule_id": "A1", "vendor": "<b>evil</b>", "reason": "&", "comparison": {}}
    )
    store.save(state)
    html = render_dashboard(elf_home)
    assert "<script>alert(1)</script>" not in html
    assert "<img src=x onerror=alert(2)>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "&lt;img src=x onerror=alert(2)&gt;" in html


def test_dashboard_empty_home_does_not_crash(tmp_path):
    html = render_dashboard(tmp_path / "empty")
    assert "Renewal Elf" in html
    assert "아직 판단 기록이 없습니다" in html


def test_http_server_serves_index_healthz_and_404(elf_home, monkeypatch):
    monkeypatch.delenv("RENEWAL_ELF_PUBLIC", raising=False)
    run_once(elf_home)
    server = make_server(elf_home, "127.0.0.1", 0)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as r:
            body = r.read().decode("utf-8")
            assert r.status == 200
            assert "Renewal Elf" in body
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=5) as r:
            assert json.loads(r.read()) == {"ok": True}
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/state.json", timeout=5) as r:
            st = json.loads(r.read())
            assert st["run_seq"] == 1
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/nope", timeout=5)
            raise AssertionError("expected 404")
        except urllib.error.HTTPError as e:
            assert e.code == 404
    finally:
        server.shutdown()
        server.server_close()
        t.join(timeout=5)


def test_public_mode_hides_state_json_and_keeps_dashboard(elf_home, monkeypatch):
    monkeypatch.setenv("RENEWAL_ELF_PUBLIC", "1")
    run_once(elf_home)
    server = make_server(elf_home, "127.0.0.1", 0)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as r:
            body = r.read().decode("utf-8")
            assert r.status == 200
            assert "Renewal Elf" in body
            assert "SAMPLE DATA ONLY" in body
            assert "state.json" in body
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=5) as r:
            assert json.loads(r.read()) == {"ok": True}
        for path in ("/state.json", "/state.json?x=1", "/state.json/"):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5)
                raise AssertionError(f"expected 404 for {path}")
            except urllib.error.HTTPError as e:
                assert e.code == 404
                assert b"run_seq" not in e.read()
    finally:
        server.shutdown()
        server.server_close()
        t.join(timeout=5)


def test_public_flag_accepts_true_like_values_only(monkeypatch):
    from renewal_elf import dashboard

    for value in ("1", "true", "TRUE", "yes", "on", " On "):
        monkeypatch.setenv("RENEWAL_ELF_PUBLIC", value)
        assert dashboard.is_public_mode() is True
    for value in ("0", "false", "", "no"):
        monkeypatch.setenv("RENEWAL_ELF_PUBLIC", value)
        assert dashboard.is_public_mode() is False
    monkeypatch.delenv("RENEWAL_ELF_PUBLIC", raising=False)
    assert dashboard.is_public_mode() is False


def test_non_loopback_bind_is_public_by_default(elf_home, monkeypatch):
    monkeypatch.delenv("RENEWAL_ELF_PUBLIC", raising=False)
    run_once(elf_home)
    server = make_server(elf_home, "0.0.0.0", 0)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as r:
            assert r.status == 200
            assert "SAMPLE DATA ONLY" in r.read().decode("utf-8")
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/state.json", timeout=5)
            raise AssertionError("expected 404 on a non-loopback bind without RENEWAL_ELF_PUBLIC=0")
        except urllib.error.HTTPError as e:
            assert e.code == 404
    finally:
        server.shutdown()
        server.server_close()
        t.join(timeout=5)

    monkeypatch.setenv("RENEWAL_ELF_PUBLIC", "0")
    server = make_server(elf_home, "0.0.0.0", 0)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/state.json", timeout=5) as r:
            assert r.status == 200
    finally:
        server.shutdown()
        server.server_close()
        t.join(timeout=5)


def test_render_dashboard_public_notice_only_in_public_mode(elf_home):
    run_once(elf_home)
    assert "SAMPLE DATA ONLY" not in render_dashboard(elf_home)
    public_html = render_dashboard(elf_home, public=True)
    assert "SAMPLE DATA ONLY" in public_html
    assert "미리내오피스" in public_html  # the sample dashboard itself is unchanged
