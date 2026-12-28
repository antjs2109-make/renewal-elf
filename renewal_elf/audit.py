"""Append-only JSONL audit trail. Deterministic (no wall-clock timestamps)."""

from __future__ import annotations

import json
from pathlib import Path


def append_audit(audit_path: str | Path, record: dict) -> None:
    path = Path(audit_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n"
    with path.open("a", encoding="utf-8") as f:
        f.write(line)


def read_audit(audit_path: str | Path) -> list[dict]:
    path = Path(audit_path)
    if not path.exists():
        return []
    out: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out
