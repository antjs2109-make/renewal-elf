from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from renewal_elf import agent
from renewal_elf.agent import AgentError, approve, reject, run_once, status
from renewal_elf.audit import read_audit
from renewal_elf.demo import seed_later_batch
from renewal_elf.state import StateStore

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def _by_source(result):
    return {d["source"]: d for d in result.decisions}


def test_run_on_samples_matches_the_six_rules(elf_home):
    r = run_once(elf_home)
    got = {d["source"]: (d["verdict"], d["rule_id"]) for d in r.decisions}
    assert got == {
        "01_mirinae_2027.txt": ("ACT", "A1"),
        "02_hangyeol_2027.txt": ("SILENT", "A2"),
        "03_mirinae_resend.txt": ("SILENT", "D1"),
        "04_saebom_2027.txt": ("ASK", "P2"),
        "05_receipt_scan.txt": ("BLOCK", "B1"),
    }
    assert r.counts == {"SILENT": 2, "ACT": 1, "ASK": 1, "BLOCK": 1}


def test_run_creates_drafts_and_zero_external_effect(elf_home):
    r = run_once(elf_home)
    d = _by_source(r)
    act = d["01_mirinae_2027.txt"]
    assert act["state"] == "drafted"
    assert act["external_effect"] is False
    email = (Path(elf_home) / act["draft"]["email"]).read_text(encoding="utf-8")
    assert "Subject: [갱신 요정] 결재 요청" in email
    assert "1,000,000원 → 1,200,000원" in email
    assert "+20.00%" in email
    assert "10% → 20%" in email  # penalty change is shown now
    assert "새로 생긴 조항" in email

    ask = d["04_saebom_2027.txt"]
    assert ask["state"] == "waiting"
    assert "email" not in ask["draft"]
    assert (Path(elf_home) / ask["draft"]["question"]).exists()

    block = d["05_receipt_scan.txt"]
    assert block["state"] == "blocked"
    assert block["vendor"] is None


def test_run_never_calls_a_connector(elf_home):
    run_once(elf_home)
    assert not (Path(elf_home) / "outbox" / "gateway_calls.jsonl").exists()
    audit = read_audit(Path(elf_home) / "audit.jsonl")
    assert audit and all(a["external_effect"] is False for a in audit)


def test_approve_sends_the_reviewed_draft_via_local_gateway(elf_home):
    r = run_once(elf_home)
    rid = _by_source(r)["01_mirinae_2027.txt"]["request_id"]
    before = (Path(elf_home) / "outbox" / f"{rid}.email.txt").read_text(encoding="utf-8")

    req = approve(elf_home, rid, gateway_mode="local")
    assert req["state"] == "approved"
    assert req["delivery"]["connector"] == "agentmail"
    assert req["delivery"]["simulated"] is True
    assert req["delivery"]["result"]["message_id"] == "local-msg-0001"
    assert req["external_effect"] is False  # simulated => no real external effect

    calls = [
        json.loads(ln)
        for ln in (Path(elf_home) / "outbox" / "gateway_calls.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    assert len(calls) == 1
    assert calls[0]["simulated"] is True
    assert calls[0]["url"].endswith("/v0/inboxes/renewal-elf@agentmail.to/messages/send")
    assert calls[0]["json"]["to"] == "owner@example.com"
    assert "1,200,000원" in calls[0]["json"]["text"]
    # the sent body is the draft the human reviewed
    assert calls[0]["json"]["subject"] in before

    audit = read_audit(Path(elf_home) / "audit.jsonl")
    approved_events = [a for a in audit if a["event"] == "approved"]
    assert len(approved_events) == 1
    assert approved_events[0]["simulated"] is True
    assert approved_events[0]["external_effect"] is False


def test_approve_twice_is_refused(elf_home):
    r = run_once(elf_home)
    rid = _by_source(r)["01_mirinae_2027.txt"]["request_id"]
    approve(elf_home, rid, gateway_mode="local")
    with pytest.raises(AgentError):
        approve(elf_home, rid, gateway_mode="local")
    calls = (Path(elf_home) / "outbox" / "gateway_calls.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(calls) == 1


def test_approve_unknown_and_non_act_are_refused(elf_home):
    r = run_once(elf_home)
    with pytest.raises(AgentError):
        approve(elf_home, "req-nope", gateway_mode="local")
    ask_id = _by_source(r)["04_saebom_2027.txt"]["request_id"]
    with pytest.raises(AgentError):
        approve(elf_home, ask_id, gateway_mode="local")
    blocked_id = _by_source(r)["05_receipt_scan.txt"]["request_id"]
    with pytest.raises(AgentError):
        approve(elf_home, blocked_id, gateway_mode="local")


def test_reject_closes_the_key_without_sending(elf_home):
    r = run_once(elf_home)
    rid = _by_source(r)["01_mirinae_2027.txt"]["request_id"]
    req = reject(elf_home, rid, reason="단가 인상 과다")
    assert req["state"] == "rejected"
    assert not (Path(elf_home) / "outbox" / "gateway_calls.jsonl").exists()

    seed_later_batch(elf_home)
    r2 = run_once(elf_home)
    assert [(d["source"], d["verdict"], d["rule_id"]) for d in r2.decisions] == [
        ("06_mirinae_2027_corrected.txt", "SILENT", "D2")
    ]
    assert "rejected" in r2.decisions[0]["reason"]


def test_closed_key_turns_reformatted_resend_silent(elf_home):
    r = run_once(elf_home)
    rid = _by_source(r)["01_mirinae_2027.txt"]["request_id"]
    approve(elf_home, rid, gateway_mode="local")

    seed_later_batch(elf_home)
    r2 = run_once(elf_home)
    assert r2.run == 2
    assert [(d["source"], d["verdict"], d["rule_id"]) for d in r2.decisions] == [
        ("06_mirinae_2027_corrected.txt", "SILENT", "D2")
    ]
    assert r2.counts["SILENT"] == 1


def test_processed_files_are_archived_and_rerun_is_noop(elf_home):
    run_once(elf_home)
    assert list((Path(elf_home) / "inbox").glob("*")) == []
    archived = sorted(p.name for p in (Path(elf_home) / "archive").glob("*"))
    assert len(archived) == 5
    assert all(a.startswith("r0001_") for a in archived)

    r2 = run_once(elf_home)
    assert r2.run == 2
    assert r2.decisions == []
    assert r2.counts == {"SILENT": 0, "ACT": 0, "ASK": 0, "BLOCK": 0}


def test_missing_baseline_blocks_a_quote(elf_home):
    shutil.rmtree(Path(elf_home) / "baseline")
    for p in (Path(elf_home) / "inbox").glob("*"):
        if not p.name.startswith("01_"):
            p.unlink()
    r = run_once(elf_home)
    assert (r.decisions[0]["verdict"], r.decisions[0]["rule_id"]) == ("BLOCK", "B1")
    assert "baseline" in r.decisions[0]["reason"]


def test_profile_tolerance_change_flips_hangyeol_to_act(elf_home):
    prof = Path(elf_home) / "profile.toml"
    prof.write_text(prof.read_text(encoding="utf-8").replace("price_tolerance_pct = 2.0", "price_tolerance_pct = 0.5"), encoding="utf-8")
    r = run_once(elf_home)
    assert _by_source(r)["02_hangyeol_2027.txt"]["verdict"] == "ACT"


def test_state_is_persisted_on_disk(elf_home):
    run_once(elf_home)
    state = StateStore(elf_home).load()
    assert state["run_seq"] == 1
    assert len(state["seen_hashes"]) == 4  # 03_mirinae_resend shares sha256 with 01
    assert len(state["requests"]) == 3
    assert len(state["decisions"]) == 5


def test_status_lists_pending_drafts(elf_home):
    run_once(elf_home)
    st = status(elf_home)
    assert st["run"] == 1
    states = {p["request_id"]: p["state"] for p in st["pending"]}
    assert sorted(states.values()) == ["blocked", "drafted", "waiting"]
    assert len(st["pending"]) == 3


def test_audit_run_records_are_deterministic(elf_home, tmp_path):
    other = tmp_path / "other-home"
    from renewal_elf.demo import seed

    seed(other, with_samples=True)
    run_once(elf_home)
    run_once(other)
    a = (Path(elf_home) / "audit.jsonl").read_text(encoding="utf-8")
    b = (Path(other) / "audit.jsonl").read_text(encoding="utf-8")
    assert a == b
    for line in a.splitlines():
        rec = json.loads(line)
        assert "time" not in rec and "timestamp" not in rec
