"""Orchestration: ``run_once`` (decide, never send) and ``approve`` / ``reject``.

The one hard invariant: ``run_once`` never touches a connector. An external
effect can happen only through ``approve``, which sends the exact draft a human
reviewed.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import audit as audit_mod
from .connectors import (
    agentmail_send,
    github_create_issue,
    resolve_connector_base,
)
from .drafts import parse_email_file, write_drafts
from .engine import evaluate, format_krw
from .gateway import LocalGateway, LiveGateway, make_gateway
from .models import VERDICTS, VERDICT_ICON, Quote
from .parser import QuoteParseError, parse_quote
from .policy import Profile, load_profile
from .state import StateStore, sha256_file


class AgentError(RuntimeError):
    """A refused operation (not an internal crash)."""


@dataclass
class RunResult:
    run: int
    decisions: list[dict] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"run": self.run, "counts": self.counts, "decisions": self.decisions}


def _load_baselines(baseline_dir: Path) -> dict[str, Quote]:
    out: dict[str, Quote] = {}
    if not baseline_dir.exists():
        return out
    for path in sorted(baseline_dir.glob("*")):
        if not path.is_file() or path.suffix.lower() not in (".txt", ".md"):
            continue
        try:
            quote = parse_quote(path.read_text(encoding="utf-8", errors="replace"))
        except QuoteParseError:
            continue
        out[quote.vendor] = quote
    return out


def _decision_record(
    *,
    request_id: str,
    verdict,
    quote: Quote | None,
    baseline: Quote | None,
    source: Path,
    sha: str,
    run_no: int,
) -> dict:
    return {
        "request_id": request_id,
        "run": run_no,
        "verdict": verdict.verdict,
        "rule_id": verdict.rule_id,
        "reason": verdict.reason,
        "question": verdict.question,
        "vendor": quote.vendor if quote else None,
        "item": quote.item if quote else None,
        "source": source.name,
        "source_sha256": sha,
        "quote": quote.to_dict() if quote else None,
        "baseline": baseline.to_dict() if baseline else None,
        "comparison": verdict.comparison.to_dict() if verdict.comparison else None,
        "state": "new",
        "external_effect": False,
        "delivery": None,
    }


def _verdict_table(decisions: list[dict]) -> str:
    lines = [
        "| # | 파일 | 공급사 | 판단 | rule | 요약 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for i, d in enumerate(decisions, 1):
        icon = VERDICT_ICON.get(d["verdict"], "")
        vendor = d.get("vendor") or "—"
        reason = d["reason"].replace("|", "/")
        lines.append(
            f"| {i} | `{d['source']}` | {vendor} | {icon} **{d['verdict']}** | `{d['rule_id']}` | {reason} |"
        )
    if not decisions:
        lines.append("| — | (빈 inbox) | — | — | — | 처리할 견적이 없습니다 |")
    return "\n".join(lines) + "\n"


def run_once(home: str | Path, *, profile: Profile | None = None) -> RunResult:
    """Scan ``inbox/`` once, decide every quote, write drafts. Never sends."""
    store = StateStore(home)
    store.ensure_dirs()
    if profile is None:
        profile = load_profile(store.profile_path)

    state = store.load()
    state["run_seq"] = int(state.get("run_seq", 0)) + 1
    run_no = int(state["run_seq"])
    baselines = _load_baselines(store.baseline_dir)

    counts = {v: 0 for v in VERDICTS}
    decisions: list[dict] = []

    inbox_files = sorted(
        p
        for p in store.inbox_dir.glob("*")
        if p.is_file() and p.suffix.lower() in (".txt", ".md")
    )

    for path in inbox_files:
        sha = sha256_file(path)
        request_id = f"req-{sha[:8]}"
        text = path.read_text(encoding="utf-8", errors="replace")
        missing: list[str] | None = None
        try:
            quote: Quote | None = parse_quote(text)
        except QuoteParseError as exc:
            quote = None
            missing = exc.missing

        baseline = baselines.get(quote.vendor) if quote else None
        verdict = evaluate(
            quote,
            baseline,
            seen_hashes=state["seen_hashes"],
            closed_keys=state["closed_keys"],
            profile=profile,
            sha256=sha,
            missing_fields=missing,
        )

        decision = _decision_record(
            request_id=request_id,
            verdict=verdict,
            quote=quote,
            baseline=baseline,
            source=path,
            sha=sha,
            run_no=run_no,
        )

        if verdict.verdict == "ACT":
            decision["state"] = "drafted"
            decision["draft"] = write_drafts(store.outbox_dir, decision)
            state["requests"][request_id] = decision
        elif verdict.verdict == "ASK":
            decision["state"] = "waiting"
            decision["draft"] = write_drafts(store.outbox_dir, decision)
            state["requests"][request_id] = decision
        elif verdict.verdict == "BLOCK":
            decision["state"] = "blocked"
            state["requests"][request_id] = decision
        else:
            decision["state"] = "silent"

        state["seen_hashes"][sha] = {
            "file": path.name,
            "run": run_no,
            "verdict": verdict.verdict,
            "request_id": request_id,
        }
        state["decisions"].append(decision)
        counts[verdict.verdict] += 1
        decisions.append(decision)

        store.archive(path, run_no)
        audit_mod.append_audit(
            store.audit_path,
            {
                "run": run_no,
                "event": "decision",
                "request_id": request_id,
                "verdict": verdict.verdict,
                "rule_id": verdict.rule_id,
                "vendor": decision["vendor"],
                "source": path.name,
                "external_effect": False,
            },
        )

    store.save(state)

    # Reports (deterministic: no timestamps, no absolute paths).
    report = {
        "run": run_no,
        "counts": counts,
        "decisions": decisions,
    }
    (store.reports_dir / "last_run.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    md = [f"# 갱신 요정 — run {run_no}", ""]
    md.append(f"- 처리한 파일: {len(decisions)}개")
    md.append(
        f"- 판단: ACT {counts['ACT']} · ASK {counts['ASK']} · BLOCK {counts['BLOCK']} · SILENT {counts['SILENT']}"
    )
    md.append("- 외부 효과: 0건 (초안만 생성, 발송은 `approve` 뒤에만)")
    md.append("")
    md.append(_verdict_table(decisions))
    (store.reports_dir / "last_run.md").write_text("\n".join(md), encoding="utf-8")

    return RunResult(run=run_no, decisions=decisions, counts=counts)


def _send_via_connector(
    store: StateStore,
    profile: Profile,
    gateway: LocalGateway | LiveGateway,
    subject: str,
    body: str,
) -> dict:
    provider = profile.connector_provider
    base = resolve_connector_base(gateway, provider)
    if provider == "agentmail":
        return agentmail_send(gateway, base, profile.agent_inbox, profile.recipient_email, subject, body)
    if provider == "github":
        return github_create_issue(gateway, base, profile.github_repo, subject, body, labels=["renewal-approval"])
    raise AgentError(f"unsupported connector provider: {provider}")


def approve(
    home: str | Path,
    request_id: str,
    *,
    gateway_mode: str = "auto",
    profile: Profile | None = None,
) -> dict:
    """Send the reviewed draft through a Sprites connector and close the key."""
    store = StateStore(home)
    if profile is None:
        profile = load_profile(store.profile_path)
    state = store.load()
    req = state["requests"].get(request_id)
    if req is None:
        raise AgentError(f"unknown request: {request_id}")
    if req["verdict"] != "ACT":
        raise AgentError(
            f"{request_id} is {req['verdict']}: only drafted ACT requests can be approved "
            "(ASK needs a human decision first; BLOCK needs manual input)"
        )
    if req["state"] != "drafted":
        raise AgentError(f"{request_id} is already {req['state']}")

    email_rel = (req.get("draft") or {}).get("email")
    if not email_rel:
        raise AgentError(f"{request_id} has no drafted email")
    draft_path = store.home / email_rel
    if not draft_path.exists():
        raise AgentError(f"draft is missing: {email_rel}")
    subject, body = parse_email_file(draft_path.read_text(encoding="utf-8"))

    gateway = make_gateway(gateway_mode, home)
    result = _send_via_connector(store, profile, gateway, subject, body)

    simulated = bool(gateway.simulated)
    req["state"] = "approved"
    req["external_effect"] = not simulated
    req["delivery"] = {
        "connector": profile.connector_provider,
        "simulated": simulated,
        "result": result,
    }
    key = req["quote"]["key"]
    state["closed_keys"][key] = {
        "request_id": request_id,
        "resolution": "approved",
        "run": state["run_seq"],
    }
    store.save(state)

    audit_mod.append_audit(
        store.audit_path,
        {
            "run": state["run_seq"],
            "event": "approved",
            "request_id": request_id,
            "verdict": req["verdict"],
            "rule_id": req["rule_id"],
            "vendor": req["vendor"],
            "connector": profile.connector_provider,
            "simulated": simulated,
            "external_effect": not simulated,
            "message_id": result.get("message_id") or result.get("id") or result.get("number"),
        },
    )
    return req


def reject(
    home: str | Path,
    request_id: str,
    *,
    reason: str = "",
) -> dict:
    """Close a request without sending anything."""
    store = StateStore(home)
    state = store.load()
    req = state["requests"].get(request_id)
    if req is None:
        raise AgentError(f"unknown request: {request_id}")
    if req["state"] not in ("drafted", "waiting"):
        raise AgentError(f"{request_id} is already {req['state']}")
    req["state"] = "rejected"
    req["rejection_reason"] = reason
    if req.get("quote"):
        state["closed_keys"][req["quote"]["key"]] = {
            "request_id": request_id,
            "resolution": "rejected",
            "run": state["run_seq"],
        }
    store.save(state)
    audit_mod.append_audit(
        store.audit_path,
        {
            "run": state["run_seq"],
            "event": "rejected",
            "request_id": request_id,
            "verdict": req["verdict"],
            "rule_id": req["rule_id"],
            "vendor": req["vendor"],
            "reason": reason,
            "external_effect": False,
        },
    )
    return req


def status(home: str | Path) -> dict:
    store = StateStore(home)
    state = store.load()
    run_no = int(state.get("run_seq", 0))
    last = [d for d in state["decisions"] if d.get("run") == run_no]
    requests = state["requests"]
    pending = [
        {
            "request_id": r["request_id"],
            "verdict": r["verdict"],
            "vendor": r.get("vendor"),
            "state": r["state"],
            "reason": r["reason"],
        }
        for r in requests.values()
        if r.get("state") in ("drafted", "waiting", "blocked")
    ]
    counts = {v: 0 for v in VERDICTS}
    for d in state["decisions"]:
        counts[d["verdict"]] = counts.get(d["verdict"], 0) + 1
    return {
        "home": str(store.home),
        "run": run_no,
        "counts_all_time": counts,
        "last_run": last,
        "pending": pending,
    }


def format_status(st: dict) -> str:
    lines = [f"갱신 요정 상태 — {st['home']} (run {st['run']})"]
    c = st["counts_all_time"]
    lines.append(
        f"전체 판단: ACT {c.get('ACT', 0)} · ASK {c.get('ASK', 0)} · BLOCK {c.get('BLOCK', 0)} · SILENT {c.get('SILENT', 0)}"
    )
    if st["pending"]:
        lines.append("대기 중:")
        for p in st["pending"]:
            lines.append(f"  - {p['request_id']} [{p['verdict']}] {p['vendor'] or '—'} ({p['state']}): {p['reason']}")
    else:
        lines.append("대기 중: 없음")
    return "\n".join(lines)


def format_krw_list(values: list[int]) -> str:
    return ", ".join(format_krw(v) for v in values)
