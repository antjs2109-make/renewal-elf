"""Data shapes shared by the parser, engine, drafts and state."""

from __future__ import annotations

from dataclasses import dataclass, field

VERDICTS = ("SILENT", "ACT", "ASK", "BLOCK")
VERDICT_ICON = {
    "SILENT": "🤫",
    "ACT": "🔔",
    "ASK": "❓",
    "BLOCK": "🧤",
}


@dataclass(frozen=True)
class Quote:
    """One renewal quote, as parsed from a text file in ``inbox/``."""

    vendor: str
    quote_date: str  # ISO YYYY-MM-DD
    valid_until: str | None
    item: str
    monthly_krw: int
    contract_months: int
    penalty_pct: float | None
    auto_renew: bool
    clauses: tuple[str, ...] = field(default_factory=tuple)

    @property
    def annual_krw(self) -> int:
        return self.monthly_krw * 12

    @property
    def total_krw(self) -> int:
        return self.monthly_krw * self.contract_months

    def key(self) -> str:
        return f"{self.vendor}|{self.quote_date}|{self.total_krw}"

    def to_dict(self) -> dict:
        return {
            "vendor": self.vendor,
            "quote_date": self.quote_date,
            "valid_until": self.valid_until,
            "item": self.item,
            "monthly_krw": self.monthly_krw,
            "contract_months": self.contract_months,
            "penalty_pct": self.penalty_pct,
            "auto_renew": self.auto_renew,
            "clauses": list(self.clauses),
            "annual_krw": self.annual_krw,
            "total_krw": self.total_krw,
            "key": self.key(),
        }


@dataclass(frozen=True)
class Comparison:
    unit_delta_pct: float
    monthly_delta_krw: int
    annual_delta_krw: int
    total_delta_krw: int
    period_changed: bool
    penalty_changed: bool
    new_clauses: tuple[str, ...]
    removed_clauses: tuple[str, ...]

    def to_dict(self) -> dict:
        return {
            "unit_delta_pct": self.unit_delta_pct,
            "monthly_delta_krw": self.monthly_delta_krw,
            "annual_delta_krw": self.annual_delta_krw,
            "total_delta_krw": self.total_delta_krw,
            "period_changed": self.period_changed,
            "penalty_changed": self.penalty_changed,
            "new_clauses": list(self.new_clauses),
            "removed_clauses": list(self.removed_clauses),
        }


@dataclass(frozen=True)
class Verdict:
    verdict: str  # SILENT | ACT | ASK | BLOCK
    rule_id: str
    reason: str
    comparison: Comparison | None = None
    question: str | None = None
