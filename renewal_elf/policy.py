"""User profile / policy (``profile.toml``) — the one file that bends the rules."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_PROFILE_TOML = """\
# 갱신 요정 프로필 — 이 파일 한 줄이면 같은 견적의 판단이 달라진다.

[user]
name = "demo_user"
role = "총무·구매"
recipient_email = "owner@example.com"   # 결재 요청을 받을 본인 메일 (데모용 자리표시자)

[connector]
provider = "agentmail"                  # agentmail | github
agent_inbox = "renewal-elf@agentmail.to" # AgentMail 커넥터에 연결한 인박스 ID (주소)
# github_repo = "your-org/renewal-elf-approvals"   # provider = "github" 일 때

[policy]
approval_limit_krw = 20000000   # 연간 계약 금액이 이 값을 넘으면 ASK (사람이 정할 일)
price_tolerance_pct = 2.0       # 단가 허용치(%). 0.5 로 바꾸면 +0.75% 견적도 ACT
notice_days = 60                # 자동연장 통지기한(일)
max_penalty_pct = 10.0          # 사내 위약금 상한(%) — 문서·표시용
"""


class ProfileError(ValueError):
    """profile.toml exists but a value is not usable."""


@dataclass(frozen=True)
class Profile:
    user_name: str = "demo_user"
    role: str = "총무·구매"
    recipient_email: str = "owner@example.com"
    connector_provider: str = "agentmail"
    agent_inbox: str = "renewal-elf@agentmail.to"
    github_repo: str = ""
    approval_limit_krw: int = 20_000_000
    price_tolerance_pct: float = 2.0
    notice_days: int = 60
    max_penalty_pct: float = 10.0


def _as_int(section: dict, key: str, default: int) -> int:
    value = section.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ProfileError(f"[policy] {key} must be a non-negative integer, got {value!r}")
    return value


def _as_float(section: dict, key: str, default: float) -> float:
    value = section.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ProfileError(f"[policy] {key} must be a non-negative number, got {value!r}")
    return float(value)


def load_profile(path: str | Path) -> Profile:
    """Load a profile; a missing file means "defaults"."""
    p = Path(path)
    if not p.exists():
        return Profile()
    try:
        data = tomllib.loads(p.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ProfileError(f"profile.toml is not valid TOML: {exc}") from exc

    user = data.get("user", {}) or {}
    conn = data.get("connector", {}) or {}
    pol = data.get("policy", {}) or {}

    provider = str(conn.get("provider", "agentmail")).strip().lower()
    if provider not in ("agentmail", "github"):
        raise ProfileError(f"[connector] provider must be agentmail or github, got {provider!r}")

    return Profile(
        user_name=str(user.get("name", "demo_user")),
        role=str(user.get("role", "총무·구매")),
        recipient_email=str(user.get("recipient_email", "owner@example.com")),
        connector_provider=provider,
        agent_inbox=str(conn.get("agent_inbox", "renewal-elf@agentmail.to")),
        github_repo=str(conn.get("github_repo", "") or ""),
        approval_limit_krw=_as_int(pol, "approval_limit_krw", 20_000_000),
        price_tolerance_pct=_as_float(pol, "price_tolerance_pct", 2.0),
        notice_days=_as_int(pol, "notice_days", 60),
        max_penalty_pct=_as_float(pol, "max_penalty_pct", 10.0),
    )
