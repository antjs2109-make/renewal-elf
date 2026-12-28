"""Persistent memory on the Sprite's durable disk.

Everything the elf remembers lives under one folder (``home``)::

    home/
      profile.toml
      inbox/        # new renewal quotes land here
      baseline/     # the last signed quote per vendor (the number to compare against)
      archive/      # processed inbox files (read-only record)
      outbox/       # drafts (email / comparison / question) + gateway_calls.jsonl
      reports/      # last_run.md / last_run.json / dashboard.html
      state.json    # seen hashes, closed keys, requests, decision log
      audit.jsonl   # append-only audit trail
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path


class StateError(RuntimeError):
    """state.json exists but cannot be trusted."""


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def empty_state() -> dict:
    return {
        "version": 1,
        "run_seq": 0,
        "seen_hashes": {},
        "closed_keys": {},
        "requests": {},
        "decisions": [],
    }


class StateStore:
    def __init__(self, home: str | Path):
        self.home = Path(home)
        self.state_path = self.home / "state.json"
        self.profile_path = self.home / "profile.toml"
        self.inbox_dir = self.home / "inbox"
        self.baseline_dir = self.home / "baseline"
        self.archive_dir = self.home / "archive"
        self.outbox_dir = self.home / "outbox"
        self.reports_dir = self.home / "reports"
        self.audit_path = self.home / "audit.jsonl"

    def ensure_dirs(self) -> None:
        for d in (
            self.home,
            self.inbox_dir,
            self.baseline_dir,
            self.archive_dir,
            self.outbox_dir,
            self.reports_dir,
        ):
            d.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict:
        if not self.state_path.exists():
            return empty_state()
        try:
            data = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise StateError(
                f"state.json is corrupt ({exc}); refusing to guess and overwrite memory"
            ) from exc
        if not isinstance(data, dict) or "seen_hashes" not in data:
            raise StateError("state.json has an unexpected shape")
        base = empty_state()
        base.update(data)
        return base

    def save(self, state: dict) -> None:
        """Atomic write: temp file in the same folder, then os.replace."""
        self.ensure_dirs()
        payload = json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        tmp = self.state_path.with_name(self.state_path.name + ".tmp")
        tmp.write_text(payload, encoding="utf-8")
        os.replace(tmp, self.state_path)

    def archive(self, path: Path, run_no: int) -> Path:
        """Move a processed inbox file into ``archive/`` (keeps the original bytes)."""
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        target = self.archive_dir / f"r{run_no:04d}_{path.name}"
        n = 1
        while target.exists():
            target = self.archive_dir / f"r{run_no:04d}_{n}_{path.name}"
            n += 1
        shutil.move(str(path), str(target))
        return target
