from __future__ import annotations

from dataclasses import replace

from renewal_elf.engine import compare, evaluate
from renewal_elf.models import Quote
from renewal_elf.policy import Profile

BASE = Quote(
    vendor="테스트상사",
    quote_date="2026-01-01",
    valid_until="2026-01-31",
    item="복합기 임대",
    monthly_krw=1_000_000,
    contract_months=24,
    penalty_pct=10.0,
    auto_renew=True,
    clauses=("자동연장 된다", "위약금 10%를 지급한다"),
)

PROFILE = Profile()  # limit 20,000,000 / tolerance 2.0%


def ev(quote, baseline=BASE, *, seen=None, closed=None, profile=PROFILE, sha="a" * 64, missing=None):
    return evaluate(
        quote,
        baseline,
        seen_hashes=seen or {},
        closed_keys=closed or {},
        profile=profile,
        sha256=sha,
        missing_fields=missing,
    )


def test_a1_price_up_beyond_tolerance_is_act():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_200_000, clauses=BASE.clauses)
    v = ev(q)
    assert (v.verdict, v.rule_id) == ("ACT", "A1")
    assert v.comparison is not None
    assert v.comparison.unit_delta_pct == 20.0
    assert v.comparison.annual_delta_krw == 2_400_000


def test_a2_within_tolerance_is_silent():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_019_000)
    v = ev(q)
    assert (v.verdict, v.rule_id) == ("SILENT", "A2")


def test_tolerance_boundary_is_inclusive():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_020_000)  # exactly +2.0%
    assert ev(q).rule_id == "A1"
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=980_000)  # exactly -2.0%
    assert ev(q).rule_id == "A1"


def test_negative_price_change_also_triggers():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=800_000)
    v = ev(q)
    assert (v.verdict, v.rule_id) == ("ACT", "A1")
    assert v.comparison.unit_delta_pct == -20.0


def test_period_change_triggers_a1_even_at_same_price():
    q = replace(BASE, quote_date="2026-12-27", contract_months=36)
    v = ev(q)
    assert (v.verdict, v.rule_id) == ("ACT", "A1")
    assert v.comparison.period_changed is True


def test_new_clause_triggers_a1_even_at_same_price():
    q = replace(
        BASE,
        quote_date="2026-12-27",
        clauses=("자동연장 된다", "위약금 10%를 지급한다", "새 조항: 소모품 별도"),
    )
    v = ev(q)
    assert (v.verdict, v.rule_id) == ("ACT", "A1")
    assert v.comparison.new_clauses == ("새 조항: 소모품 별도",)


def test_p2_ask_overrides_a1_when_annual_over_limit():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_900_000)
    v = ev(q)
    assert (v.verdict, v.rule_id) == ("ASK", "P2")
    assert "22,800,000원" in v.reason
    assert v.question and "20,000,000원" in v.question


def test_d1_duplicate_hash_is_silent_first():
    seen = {"a" * 64: {"file": "x.txt", "run": 1, "verdict": "ACT"}}
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=9_999_999)
    v = ev(q, seen=seen)
    assert (v.verdict, v.rule_id) == ("SILENT", "D1")


def test_d2_closed_key_is_silent():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_200_000)
    closed = {q.key(): {"request_id": "req-1", "resolution": "approved"}}
    v = ev(q, closed=closed)
    assert (v.verdict, v.rule_id) == ("SILENT", "D2")
    assert "approved" in v.reason


def test_b1_no_baseline_is_block():
    q = replace(BASE, vendor="처음보는공급사")
    v = ev(q, baseline=None)
    assert (v.verdict, v.rule_id) == ("BLOCK", "B1")
    assert v.question


def test_b1_parse_failure_is_block_with_missing_fields():
    v = ev(None, baseline=None, missing=["월 단가", "계약기간"])
    assert (v.verdict, v.rule_id) == ("BLOCK", "B1")
    assert "월 단가" in v.reason and "계약기간" in v.reason


def test_profile_tolerance_bends_the_verdict():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_006_000)  # +0.6%
    assert ev(q).verdict == "SILENT"
    strict = Profile(price_tolerance_pct=0.5)
    assert ev(q, profile=strict).verdict == "ACT"


def test_profile_limit_bends_ask():
    q = replace(BASE, quote_date="2026-12-27", monthly_krw=1_200_000)  # annual 14.4M
    assert ev(q).verdict == "ACT"
    low_limit = Profile(approval_limit_krw=10_000_000)
    assert ev(q, profile=low_limit).verdict == "ASK"


def test_compare_removed_clauses_and_penalty_change():
    q = replace(BASE, quote_date="2026-12-27", penalty_pct=20.0, clauses=("자동연장 된다",))
    c = compare(q, BASE)
    assert c.penalty_changed is True
    assert c.removed_clauses == ("위약금 10%를 지급한다",)
    assert c.new_clauses == ()
