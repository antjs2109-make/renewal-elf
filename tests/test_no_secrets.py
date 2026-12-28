"""Vault hygiene: the repo must never contain a real credential.

Sprites connectors keep the key outside the Sprite; this test makes sure we
do not accidentally paste one into the code, samples or docs either.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TOKEN_PATTERNS = [
    re.compile(r"am_[A-Za-z0-9]{20,}"),  # AgentMail key style
    re.compile(r"re_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]

TEXT_SUFFIXES = {".py", ".md", ".toml", ".txt", ".sh", ".yml", ".yaml", ".json", ".html"}


def _files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in {".git", "__pycache__", ".pytest_cache", "node_modules"} for part in path.parts):
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            yield path


def test_no_credential_like_tokens_in_repo():
    offenders = []
    for path in _files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for pat in TOKEN_PATTERNS:
            if pat.search(text):
                offenders.append((str(path.relative_to(ROOT)), pat.pattern))
    assert offenders == []


def test_gateway_code_never_sets_authorization_header():
    import re

    code = (ROOT / "renewal_elf" / "gateway.py").read_text(encoding="utf-8")
    # Drop module/class/function docstrings; the word only appears there as a warning.
    body = re.sub(r'""".*?"""', "", code, flags=re.DOTALL)
    body = "\n".join(ln for ln in body.splitlines() if not ln.strip().startswith("#"))
    assert "authorization" not in body.lower()
    assert body.count("add_header") == 1  # only Content-Type is added


def test_samples_are_synthetic_placeholders():
    profile = (ROOT / "samples" / "profile.toml").read_text(encoding="utf-8")
    assert "owner@example.com" in profile
    assert "renewal-elf@agentmail.to" in profile
