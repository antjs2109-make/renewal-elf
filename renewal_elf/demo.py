"""Deterministic built-in demo: six quotes, six verdicts, one approval.

All quotes are synthetic. Nothing leaves the machine (local simulated gateway).
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from .agent import approve, run_once, status
from .dashboard import render_dashboard
from .gateway import LocalGateway
from .models import VERDICT_ICON
from .state import StateStore

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"

EXPECTED = [
    ("01_mirinae_2027.txt", "ACT", "A1"),
    ("02_hangyeol_2027.txt", "SILENT", "A2"),
    ("03_mirinae_resend.txt", "SILENT", "D1"),
    ("04_saebom_2027.txt", "ASK", "P2"),
    ("05_receipt_scan.txt", "BLOCK", "B1"),
]


def seed(home: str | Path, with_samples: bool = True) -> Path:
    """Create a fresh workspace (profile, baseline, inbox) from ``samples/``."""
    store = StateStore(home)
    store.ensure_dirs()
    if with_samples:
        shutil.copyfile(SAMPLES_DIR / "profile.toml", store.profile_path)
        for f in sorted((SAMPLES_DIR / "baseline").glob("*.txt")):
            shutil.copyfile(f, store.baseline_dir / f.name)
        for f in sorted((SAMPLES_DIR / "inbox").glob("*.txt")):
            shutil.copyfile(f, store.inbox_dir / f.name)
    return store.home


def seed_later_batch(home: str | Path) -> None:
    store = StateStore(home)
    for f in sorted((SAMPLES_DIR / "inbox_later").glob("*.txt")):
        shutil.copyfile(f, store.inbox_dir / f.name)


def run_demo(base_dir: str | Path | None = None) -> dict:
    if base_dir is None:
        base_dir = Path(tempfile.mkdtemp(prefix="renewal-elf-demo-"))
    home = Path(base_dir) / "elf-home"
    if home.exists():
        shutil.rmtree(home)
    seed(home, with_samples=True)
    store = StateStore(home)

    # --- Run 1: five quotes in the inbox --------------------------------
    r1 = run_once(home)
    got1 = [(d["source"], d["verdict"], d["rule_id"]) for d in r1.decisions]

    act = next(d for d in r1.decisions if d["verdict"] == "ACT")

    # --- Human approves the ACT draft: the only connector call ----------
    approved = approve(home, act["request_id"], gateway_mode="local")

    # --- Run 2: a reformatted resend of the now-closed quote ------------
    seed_later_batch(home)
    r2 = run_once(home)
    got2 = [(d["source"], d["verdict"], d["rule_id"]) for d in r2.decisions]

    # --- Dashboard artifact (what `serve` renders) ----------------------
    (store.reports_dir / "dashboard.html").write_text(render_dashboard(home), encoding="utf-8")

    gateway = LocalGateway(home)
    calls = gateway.recorded_calls()
    st = status(home)

    ok = got1 == EXPECTED and got2 == [("06_mirinae_2027_corrected.txt", "SILENT", "D2")]

    return {
        "home": str(home),
        "run1": got1,
        "run2": got2,
        "approved": {
            "request_id": approved["request_id"],
            "state": approved["state"],
            "connector": approved["delivery"]["connector"],
            "simulated": approved["delivery"]["simulated"],
            "message_id": approved["delivery"]["result"].get("message_id"),
        },
        "gateway_calls": len(calls),
        "gateway_call": calls[0] if calls else None,
        "status": st,
        "ok": ok,
        "expected_run1": EXPECTED,
        "expected_run2": [("06_mirinae_2027_corrected.txt", "SILENT", "D2")],
    }


def format_demo(result: dict) -> str:
    lines: list[str] = []
    lines.append("갱신 요정 demo — 결정론 · 로컬(시뮬레이션) 게이트웨이")
    lines.append("")
    lines.append("run 1 — inbox 5건")
    for i, (name, verdict, rule) in enumerate(result["run1"], 1):
        icon = VERDICT_ICON.get(verdict, "")
        lines.append(f"  {i}. {icon} {verdict:<6} rule {rule:<2}  {name}")
    lines.append("")
    a = result["approved"]
    lines.append(
        f"approve {a['request_id']} → {a['state']} · connector={a['connector']} · "
        f"simulated={a['simulated']} · message_id={a['message_id']}"
    )
    lines.append("")
    lines.append("run 2 — 종결된 건의 재발송(서식만 다름)")
    for i, (name, verdict, rule) in enumerate(result["run2"], 1):
        icon = VERDICT_ICON.get(verdict, "")
        lines.append(f"  {i}. {icon} {verdict:<6} rule {rule:<2}  {name}")
    lines.append("")
    lines.append(f"게이트웨이 호출 기록: {result['gateway_calls']}건 (모두 simulated=true, 키 없음)")
    lines.append(f"대시보드 HTML: {result['home']}/reports/dashboard.html")
    lines.append("")
    lines.append("RESULT: " + ("6/6 PASS" if result["ok"] else "MISMATCH — see expected"))
    if not result["ok"]:
        lines.append(f"  expected run1={result['expected_run1']}")
        lines.append(f"  expected run2={result['expected_run2']}")
    return "\n".join(lines)
