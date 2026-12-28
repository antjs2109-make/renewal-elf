from __future__ import annotations

from pathlib import Path

import pytest

from renewal_elf.parser import QuoteParseError, normalize_clause, parse_quote

SAMPLES = Path(__file__).resolve().parent.parent / "samples"

FULL = """\
미리내오피스 복합기 임대 갱신 견적서
공급사: 미리내오피스
견적일: 2026-12-27
견적 유효기간: 2027-01-15
품목: 복합기 임대 12대

[기본 조건]
1. 월 단가: 1,200,000원 (VAT 별도)
2. 계약기간: 2년
3. 납품 및 설치: 계약일로부터 7일 이내

[특약사항]
4. 계약기간 만료 1개월 전까지 서면 통지가 없으면 1년 자동연장 된다.
5. 중도해지 시 잔여금액의 20%를 위약금으로 지급한다.
6. 소모품 비용은 별도로 한다.
"""


def test_parse_full_quote():
    q = parse_quote(FULL)
    assert q.vendor == "미리내오피스"
    assert q.quote_date == "2026-12-27"
    assert q.valid_until == "2027-01-15"
    assert q.item == "복합기 임대 12대"
    assert q.monthly_krw == 1_200_000
    assert q.contract_months == 24
    assert q.penalty_pct == 20.0
    assert q.auto_renew is True
    assert q.annual_krw == 14_400_000
    assert q.total_krw == 28_800_000
    assert q.key() == "미리내오피스|2026-12-27|28800000"


def test_missing_fields_are_listed_not_guessed():
    text = "스캔 영수증\n2026-12-20 결제 132,000원\n"
    with pytest.raises(QuoteParseError) as exc:
        parse_quote(text)
    assert "공급사" in exc.value.missing
    assert "월 단가" in exc.value.missing
    assert "계약기간" in exc.value.missing


def test_period_in_months_and_decimal_years():
    text = FULL.replace("2. 계약기간: 2년", "2. 계약기간: 18개월")
    assert parse_quote(text).contract_months == 18
    text = FULL.replace("2. 계약기간: 2년", "2. 계약기간: 1.5년")
    assert parse_quote(text).contract_months == 18


def test_money_without_comma_and_won_sign():
    text = FULL.replace("1. 월 단가: 1,200,000원 (VAT 별도)", "1. 월 단가: ₩1200000")
    assert parse_quote(text).monthly_krw == 1_200_000


def test_penalty_percentage_before_the_word():
    # "20%를 위약금으로" — the % comes before the word 위약금.
    assert parse_quote(FULL).penalty_pct == 20.0
    baseline = (SAMPLES / "baseline" / "mirinae_office.txt").read_text(encoding="utf-8")
    assert parse_quote(baseline).penalty_pct == 10.0


def test_penalty_absent_is_none():
    text = FULL.replace(
        "5. 중도해지 시 잔여금액의 20%를 위약금으로 지급한다.\n", "5. 위약금 조항은 없다.\n"
    )
    assert parse_quote(text).penalty_pct is None


def test_clauses_come_only_from_special_section_and_are_normalized():
    q = parse_quote(FULL)
    assert len(q.clauses) == 3
    assert all("월 단가" not in c for c in q.clauses)
    assert "중도해지 시 잔여금액의 20%를 위약금으로 지급한다" in q.clauses
    assert normalize_clause("  중도해지   시  잔여금액의 20%를 위약금으로 지급한다. ") == (
        "중도해지 시 잔여금액의 20%를 위약금으로 지급한다"
    )


def test_quote_without_special_section_has_no_clauses():
    text = FULL.split("[특약사항]")[0]
    q = parse_quote(text)
    assert q.clauses == ()
    assert q.auto_renew is False
    assert q.penalty_pct is None


def test_date_dots_are_normalized():
    text = FULL.replace("견적일: 2026-12-27", "견적일: 2026.1.5").replace(
        "견적 유효기간: 2027-01-15", "견적 유효기간: 2027.2.9"
    )
    q = parse_quote(text)
    assert q.quote_date == "2026-01-05"
    assert q.valid_until == "2027-02-09"
