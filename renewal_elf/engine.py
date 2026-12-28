"""The decision core: six deterministic rules, first match wins.

Priority
--------
1. D1  same sha256 already seen (resend)                    -> SILENT
2. D2  same (vendor, quote_date, total) already closed     -> SILENT
3. B1  missing fields / no baseline (never guess)          -> BLOCK
4. P2  annual amount above the approval limit             -> ASK
5. A1  price move >= tolerance, or period / clause change  -> ACT
6. A2  none of the above (immaterial change)               -> SILENT
"""

from __future__ import annotations

from decimal import Decimal

from .models import Comparison, Quote, Verdict
from .policy import Profile


def compare(quote: Quote, baseline: Quote) -> Comparison:
    delta_pct = round((quote.monthly_krw - baseline.monthly_krw) / baseline.monthly_krw * 100, 2)
    new_clauses = tuple(sorted(set(quote.clauses) - set(baseline.clauses)))
    removed_clauses = tuple(sorted(set(baseline.clauses) - set(quote.clauses)))
    return Comparison(
        unit_delta_pct=delta_pct,
        monthly_delta_krw=quote.monthly_krw - baseline.monthly_krw,
        annual_delta_krw=quote.annual_krw - baseline.annual_krw,
        total_delta_krw=quote.total_krw - baseline.total_krw,
        period_changed=quote.contract_months != baseline.contract_months,
        penalty_changed=quote.penalty_pct != baseline.penalty_pct,
        new_clauses=new_clauses,
        removed_clauses=removed_clauses,
    )


def _price_changed(quote: Quote, baseline: Quote, tolerance_pct: float) -> bool:
    """Exact integer comparison: |new-old|*100 >= tolerance*old (no float drift)."""
    diff = abs(quote.monthly_krw - baseline.monthly_krw)
    return Decimal(diff) * 100 >= Decimal(str(tolerance_pct)) * Decimal(baseline.monthly_krw)


def format_krw(n: int) -> str:
    return f"{n:,}원"


def format_signed_krw(n: int) -> str:
    return f"{n:+,}원"


def evaluate(
    quote: Quote | None,
    baseline: Quote | None,
    *,
    seen_hashes: dict,
    closed_keys: dict,
    profile: Profile,
    sha256: str | None = None,
    missing_fields: list[str] | None = None,
) -> Verdict:
    # B1 (parse) — the parser could not read the required fields.
    if quote is None:
        missing = missing_fields or []
        return Verdict(
            verdict="BLOCK",
            rule_id="B1",
            reason="견적에서 필수 항목을 찾지 못했다: " + ", ".join(missing) + " — 추정하지 않는다",
            question="수동 입력 필요: 월 단가, 계약기간, 공급사",
        )

    # D1 — same bytes seen before.
    if sha256 and sha256 in seen_hashes:
        return Verdict(
            verdict="SILENT",
            rule_id="D1",
            reason="이미 본 파일이다 (재발송, sha256 일치)",
        )

    # D2 — same (vendor, quote_date, total) already closed.
    key = quote.key()
    if key in closed_keys:
        info = closed_keys[key]
        return Verdict(
            verdict="SILENT",
            rule_id="D2",
            reason=f"같은 공급사·견적일·총액의 건이 이미 종결됐다 ({info.get('resolution', 'closed')})",
        )

    # B1 — no baseline to compare against.
    if baseline is None:
        return Verdict(
            verdict="BLOCK",
            rule_id="B1",
            reason=f"'{quote.vendor}' 직전 견적(baseline)이 없다 — 비교 기준선 없이 판단하지 않는다",
            question="baseline 폴더에 직전 승인 견적을 넣어 주세요",
        )

    comp = compare(quote, baseline)

    # P2 — above the approval limit: a human decides.
    if quote.annual_krw > profile.approval_limit_krw:
        return Verdict(
            verdict="ASK",
            rule_id="P2",
            reason=(
                f"연간 계약 금액 {format_krw(quote.annual_krw)} > 결재 한도 "
                f"{format_krw(profile.approval_limit_krw)} — 사람이 정할 일"
            ),
            comparison=comp,
            question=(
                f"연간 {format_krw(quote.annual_krw)}은 결재 한도 "
                f"{format_krw(profile.approval_limit_krw)}을 넘습니다. "
                "결재권자에게 올릴까요? (초안은 보류)"
            ),
        )

    # A1 — material change.
    price_up = _price_changed(quote, baseline, profile.price_tolerance_pct)
    material = price_up or comp.period_changed or bool(comp.new_clauses)
    if material:
        bits: list[str] = []
        if price_up:
            bits.append(
                f"단가 변화 {comp.unit_delta_pct:+.2f}% ≥ 허용치 {profile.price_tolerance_pct:g}%"
            )
        if comp.period_changed:
            bits.append(f"계약기간 {baseline.contract_months}개월 → {quote.contract_months}개월")
        if comp.new_clauses:
            bits.append(f"새 조항 {len(comp.new_clauses)}건")
        return Verdict(
            verdict="ACT",
            rule_id="A1",
            reason=" · ".join(bits),
            comparison=comp,
        )

    # A2 — immaterial.
    return Verdict(
        verdict="SILENT",
        rule_id="A2",
        reason=(
            f"단가 변화 {comp.unit_delta_pct:+.2f}% < 허용치 {profile.price_tolerance_pct:g}%, "
            "기간·조항 변동 없음"
        ),
        comparison=comp,
    )
