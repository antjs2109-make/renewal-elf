"""Deterministic parser for Korean renewal quotes (plain text).

No guessing: if a required field is missing, raise ``QuoteParseError`` and let
the engine answer BLOCK/B1 with the missing field names.
"""

from __future__ import annotations

import re

from .models import Quote

_FIELD_DATE = r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})"


class QuoteParseError(ValueError):
    """A quote file is missing one or more required fields."""

    def __init__(self, missing: list[str], message: str | None = None):
        self.missing = list(missing)
        if message is None:
            message = "견적에서 다음 항목을 찾지 못했습니다: " + ", ".join(self.missing)
        super().__init__(message)


def _norm_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")


def _field(text: str, label: str) -> str | None:
    pattern = rf"^[ \t]*{label}[ \t]*[:：][ \t]*(.+?)[ \t]*$"
    m = re.search(pattern, text, re.MULTILINE)
    if not m:
        return None
    value = m.group(1).strip()
    return value or None


def _norm_date(value: str) -> str | None:
    m = re.search(_FIELD_DATE, value)
    if not m:
        return None
    y, mo, d = (int(g) for g in m.groups())
    if not (1 <= mo <= 12 and 1 <= d <= 31):
        return None
    return f"{y:04d}-{mo:02d}-{d:02d}"


def normalize_clause(text: str) -> str:
    """Collapse whitespace and drop a trailing full stop."""
    s = re.sub(r"\s+", " ", text).strip()
    return s.rstrip(".").strip()


def _clauses(text: str) -> tuple[str, ...]:
    """Lines numbered ``1. ...`` inside the ``[특약사항]`` section only."""
    lines = text.split("\n")
    in_special = False
    found: set[str] = set()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_special = "특약" in stripped
            continue
        if not in_special:
            continue
        m = re.match(r"^\s*\d+[.)]\s*(.+?)\s*$", line)
        if m:
            clause = normalize_clause(m.group(1))
            if clause:
                found.add(clause)
    return tuple(sorted(found))


def parse_quote(text: str) -> Quote:
    text = _norm_text(text)
    missing: list[str] = []

    vendor = _field(text, "공급사")
    if not vendor:
        missing.append("공급사")

    quote_date_raw = _field(text, "견적일")
    quote_date = _norm_date(quote_date_raw) if quote_date_raw else None
    if not quote_date:
        missing.append("견적일")

    valid_raw = _field(text, "견적\\s*유효기간")
    valid_until = _norm_date(valid_raw) if valid_raw else None

    item = _field(text, "품목")
    if not item:
        missing.append("품목")

    monthly = None
    m = re.search(
        r"^[ \t]*(?:\d+[.)]?\s*)?월\s*단가[ \t]*[:：]?[ \t]*(?:₩|KRW)?[ \t]*([\d][\d,]*)[ \t]*원?",
        text,
        re.MULTILINE,
    )
    if m:
        monthly = int(m.group(1).replace(",", ""))
        if monthly <= 0:
            monthly = None
    if monthly is None:
        missing.append("월 단가")

    contract_months = None
    m = re.search(
        r"^[ \t]*(?:\d+[.)]?\s*)?계약\s*기간[ \t]*[:：]?[ \t]*(\d+(?:\.\d+)?)[ \t]*(년|개월)",
        text,
        re.MULTILINE,
    )
    if m:
        value = float(m.group(1))
        unit = m.group(2)
        months = value * 12 if unit == "년" else value
        if months > 0 and float(months).is_integer():
            contract_months = int(months)
    if contract_months is None:
        missing.append("계약기간")

    if missing:
        raise QuoteParseError(missing)

    penalty_pct = None
    for line in text.split("\n"):
        if "위약금" not in line:
            continue
        m = re.search(r"(\d+(?:\.\d+)?)\s*%", line)
        if m:
            penalty_pct = float(m.group(1))
            break

    auto_renew = bool(re.search(r"자동\s*(?:연장|갱신)", text))

    return Quote(
        vendor=vendor,  # type: ignore[arg-type]
        quote_date=quote_date,  # type: ignore[arg-type]
        valid_until=valid_until,
        item=item,  # type: ignore[arg-type]
        monthly_krw=monthly,  # type: ignore[arg-type]
        contract_months=contract_months,  # type: ignore[arg-type]
        penalty_pct=penalty_pct,
        auto_renew=auto_renew,
        clauses=_clauses(text),
    )
