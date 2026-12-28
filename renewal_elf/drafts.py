"""Draft artifacts: the approval-request email and the comparison sheet.

Drafts are written to ``outbox/`` and nothing is ever sent from here.
Sending happens only in ``agent.approve`` through a Sprites connector.
"""

from __future__ import annotations

from pathlib import Path

from .models import VERDICT_ICON


def _krw(n: int) -> str:
    return f"{n:,}원"


def _skrw(n: int) -> str:
    return f"{n:+,}원"


def _pct(d: float) -> str:
    return f"{d:+.2f}%"


def _yn(flag: bool) -> str:
    return "있음" if flag else "없음"


def render_email(decision: dict) -> tuple[str, str]:
    """Return (subject, plain-text body) for an ACT or ASK decision."""
    q = decision["quote"]
    b = decision.get("baseline") or {}
    c = decision.get("comparison") or {}
    verdict = decision["verdict"]
    header = "결재 요청" if verdict == "ACT" else "확인 필요"
    subject = (
        f"[갱신 요정] {header} — {q['vendor']} {q['item']} "
        f"월 {_krw(q['monthly_krw'])} ({_pct(c.get('unit_delta_pct', 0.0))})"
    )

    lines: list[str] = []
    lines.append(f"갱신 요정 — {header} ({verdict} · rule {decision['rule_id']})")
    lines.append("")
    lines.append(f"공급사: {q['vendor']}")
    lines.append(f"품목: {q['item']}")
    lines.append(f"견적일: {q['quote_date']}" + (f" (유효기간 {q['valid_until']})" if q.get("valid_until") else ""))
    lines.append("")
    lines.append("숫자 비교 (직전 승인 견적 → 이번 견적)")
    lines.append(f"  월 단가      {_krw(b.get('monthly_krw', 0))} → {_krw(q['monthly_krw'])}  ({_skrw(c.get('monthly_delta_krw', 0))}, {_pct(c.get('unit_delta_pct', 0.0))})")
    lines.append(f"  연간 금액    {_krw(b.get('annual_krw', 0))} → {_krw(q['annual_krw'])}  ({_skrw(c.get('annual_delta_krw', 0))})")
    lines.append(
        f"  계약기간      {b.get('contract_months', 0)}개월 → {q['contract_months']}개월  "
        f"({'변동' if c.get('period_changed') else '변동 없음'})"
    )
    lines.append(f"  총액         {_krw(b.get('total_krw', 0))} → {_krw(q['total_krw'])}  ({_skrw(c.get('total_delta_krw', 0))})")
    bp = b.get("penalty_pct")
    qp = q.get("penalty_pct")
    lines.append(
        f"  위약금       {('없음' if bp is None else f'{bp:g}%')} → {('없음' if qp is None else f'{qp:g}%')}  "
        f"({'변동' if c.get('penalty_changed') else '변동 없음'})"
    )
    lines.append(f"  자동연장     {_yn(bool(b.get('auto_renew')))} → {_yn(bool(q.get('auto_renew')))}")
    lines.append("")

    new_clauses = c.get("new_clauses") or []
    if new_clauses:
        lines.append("새로 생긴 조항")
        for cl in new_clauses:
            lines.append(f"  - {cl}")
        lines.append("")
    removed = c.get("removed_clauses") or []
    if removed:
        lines.append("빠진 조항")
        for cl in removed:
            lines.append(f"  - {cl}")
        lines.append("")

    lines.append(f"판단: {verdict} · rule {decision['rule_id']} — {decision['reason']}")
    if decision.get("question"):
        lines.append(f"질문: {decision['question']}")
    lines.append("")
    lines.append(
        f"요청: 이 내용으로 진행해도 되는지 회신해 주세요. 승인하면 "
        f"`python -m renewal_elf approve {decision['request_id']}` 로 발송합니다."
    )
    lines.append("(승인 전에는 아무것도 발송하지 않습니다 — 이 메일은 초안입니다.)")
    return subject, "\n".join(lines) + "\n"


def render_comparison_md(decision: dict) -> str:
    q = decision["quote"]
    b = decision.get("baseline") or {}
    c = decision.get("comparison") or {}
    icon = VERDICT_ICON.get(decision["verdict"], "")
    out: list[str] = []
    out.append(f"# {icon} {decision['request_id']} — {q['vendor']} {q['item']}")
    out.append("")
    out.append(f"- 판단: **{decision['verdict']}** · rule `{decision['rule_id']}`")
    out.append(f"- 이유: {decision['reason']}")
    out.append(f"- 출처: `{decision.get('source', '')}` (sha256 `{(decision.get('source_sha256') or '')[:16]}…`)")
    out.append("")
    out.append("| 항목 | 직전 승인 | 이번 견적 | 변화 |")
    out.append("| --- | ---: | ---: | ---: |")
    out.append(f"| 월 단가 | {_krw(b.get('monthly_krw', 0))} | {_krw(q['monthly_krw'])} | {_pct(c.get('unit_delta_pct', 0.0))} ({_skrw(c.get('monthly_delta_krw', 0))}) |")
    out.append(f"| 연간 금액 | {_krw(b.get('annual_krw', 0))} | {_krw(q['annual_krw'])} | {_skrw(c.get('annual_delta_krw', 0))} |")
    out.append(f"| 계약기간 | {b.get('contract_months', 0)}개월 | {q['contract_months']}개월 | {'변동' if c.get('period_changed') else '변동 없음'} |")
    out.append(f"| 총액 | {_krw(b.get('total_krw', 0))} | {_krw(q['total_krw'])} | {_skrw(c.get('total_delta_krw', 0))} |")
    bp = b.get("penalty_pct")
    qp = q.get("penalty_pct")
    out.append(f"| 위약금 | {'없음' if bp is None else f'{bp:g}%'} | {'없음' if qp is None else f'{qp:g}%'} | {'변동' if c.get('penalty_changed') else '변동 없음'} |")
    out.append("")
    new_clauses = c.get("new_clauses") or []
    if new_clauses:
        out.append("## 새로 생긴 조항")
        for cl in new_clauses:
            out.append(f"- {cl}")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_email_file(decision: dict) -> str:
    subject, body = render_email(decision)
    return f"Subject: {subject}\nX-Renewal-Elf-Request: {decision['request_id']}\n\n{body}"


def parse_email_file(text: str) -> tuple[str, str]:
    """Split the stored draft back into (subject, body)."""
    lines = text.replace("\r\n", "\n").split("\n")
    subject = ""
    idx = 0
    for i, line in enumerate(lines):
        if line.startswith("Subject:"):
            subject = line[len("Subject:") :].strip()
            idx = i + 1
            break
    while idx < len(lines) and not lines[idx].startswith("X-Renewal-Elf-Request:"):
        idx += 1
    if idx < len(lines):
        idx += 1
    while idx < len(lines) and lines[idx] == "":
        idx += 1
    return subject, "\n".join(lines[idx:]) + ("\n" if lines and lines[-1] != "" else "")


def write_drafts(outbox_dir: Path, decision: dict) -> dict:
    """ACT -> email + comparison sheet. ASK -> comparison sheet + question (no email draft)."""
    outbox_dir = Path(outbox_dir)
    outbox_dir.mkdir(parents=True, exist_ok=True)
    rid = decision["request_id"]
    paths: dict[str, str] = {}
    comp_rel = f"outbox/{rid}.comparison.md"
    (outbox_dir / f"{rid}.comparison.md").write_text(render_comparison_md(decision), encoding="utf-8")
    paths["comparison"] = comp_rel
    if decision["verdict"] == "ACT":
        email_rel = f"outbox/{rid}.email.txt"
        (outbox_dir / f"{rid}.email.txt").write_text(render_email_file(decision), encoding="utf-8")
        paths["email"] = email_rel
    if decision.get("question"):
        q_rel = f"outbox/{rid}.question.txt"
        (outbox_dir / f"{rid}.question.txt").write_text(decision["question"] + "\n", encoding="utf-8")
        paths["question"] = q_rel
    return paths
