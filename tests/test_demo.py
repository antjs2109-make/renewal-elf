from __future__ import annotations

from pathlib import Path

from renewal_elf.demo import EXPECTED, format_demo, run_demo


def test_demo_six_of_six(tmp_path):
    result = run_demo(tmp_path / "demo")
    assert result["ok"] is True
    assert result["run1"] == EXPECTED
    assert result["run2"] == [("06_mirinae_2027_corrected.txt", "SILENT", "D2")]
    assert result["approved"]["state"] == "approved"
    assert result["approved"]["simulated"] is True
    assert result["gateway_calls"] == 1
    assert result["gateway_call"]["simulated"] is True
    assert result["gateway_call"]["url"].endswith("/messages/send")


def test_demo_is_deterministic(tmp_path):
    a = run_demo(tmp_path / "a")
    b = run_demo(tmp_path / "b")
    for key in ("run1", "run2", "approved", "gateway_calls", "gateway_call", "ok"):
        assert a[key] == b[key], key
    audit_a = (Path(a["home"]) / "audit.jsonl").read_text(encoding="utf-8")
    audit_b = (Path(b["home"]) / "audit.jsonl").read_text(encoding="utf-8")
    assert audit_a == audit_b
    state_a = (Path(a["home"]) / "state.json").read_text(encoding="utf-8")
    state_b = (Path(b["home"]) / "state.json").read_text(encoding="utf-8")
    assert state_a == state_b


def test_demo_writes_dashboard_and_reports(tmp_path):
    result = run_demo(tmp_path / "demo")
    home = Path(result["home"])
    html = (home / "reports" / "dashboard.html").read_text(encoding="utf-8")
    assert "Renewal Elf" in html
    assert "갱신 요정" in html
    assert "미리내오피스" in html
    assert "req-" in html
    assert (home / "reports" / "last_run.md").exists()
    assert (home / "reports" / "last_run.json").exists()


def test_format_demo_mentions_pass(tmp_path):
    result = run_demo(tmp_path / "demo")
    text = format_demo(result)
    assert "6/6 PASS" in text
    assert "simulated=True" in text
