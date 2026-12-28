from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_cli(*args, check=False):
    return subprocess.run(
        [sys.executable, "-m", "renewal_elf", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=check,
    )


def test_cli_version():
    p = run_cli("--version")
    assert p.returncode == 0
    assert "renewal-elf 0.1.0" in p.stdout


def test_cli_demo_passes():
    p = run_cli("demo")
    assert p.returncode == 0, p.stderr
    assert "6/6 PASS" in p.stdout


def test_cli_init_run_status_approve_flow(tmp_path):
    home = str(tmp_path / "home")
    p = run_cli("--home", home, "init", "--with-samples")
    assert p.returncode == 0 and "초기화 완료" in p.stdout

    p = run_cli("--home", home, "run", "--json")
    assert p.returncode == 0, p.stderr
    data = json.loads(p.stdout)
    assert data["counts"] == {"SILENT": 2, "ACT": 1, "ASK": 1, "BLOCK": 1}
    act = next(d for d in data["decisions"] if d["verdict"] == "ACT")

    p = run_cli("--home", home, "status")
    assert p.returncode == 0 and act["request_id"] in p.stdout

    p = run_cli("--home", home, "approve", act["request_id"], "--gateway", "local")
    assert p.returncode == 0, p.stderr
    assert "승인 완료" in p.stdout and "simulated=True" in p.stdout

    p = run_cli("--home", home, "connectors")
    assert p.returncode == 0 and "로컬 모드" in p.stdout


def test_cli_errors_return_exit_code_2(tmp_path):
    home = str(tmp_path / "nohome")
    p = run_cli("--home", home, "approve", "req-missing", "--gateway", "local")
    assert p.returncode == 2
    assert "오류" in p.stderr
