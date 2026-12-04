"""Core data types for spending-agent."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

CATEGORIES: tuple[str, ...] = (
    "groceries",
    "dining",
    "transport",
    "subscriptions",
    "utilities",
)

INTENTS: tuple[str, ...] = (
    "total",          # how much spent on X in a period
    "count",          # how many payments of X
    "biggest_expense",  # single largest transaction
    "top_category",   # which category cost the most
    "list",           # list the matching transactions
    "average",        # average monthly spend on X
)


@dataclass(frozen=True)
class Transaction:
    """One spending transaction from a statement CSV."""

    date: date
    merchant: str
    category: str
    amount: float  # positive = money spent
    description: str = ""

    def cite(self) -> str:
        """Short citation used in answers, e.g. '2026-11-04 — Safeway ($86.20)'."""
        return f"{self.date.isoformat()} — {self.merchant} (${self.amount:.2f})"


@dataclass(frozen=True)
class Plan:
    """What the planner decided the user is asking for."""

    intent: str
    category: str | None = None
    year: int | None = None
    month: int | None = None  # 1-12, None = all months in the data
    limit: int = 5

    def period_label(self) -> str:
        if self.year and self.month:
            from calendar import month_name

            return f"{month_name[self.month]} {self.year}"
        if self.year:
            return str(self.year)
        return "all time"


@dataclass
class Answer:
    """Structured result of one agent run."""

    text: str
    value: float | str | None = None
    unit: str | None = None  # "usd" | "count" | "category"
    citations: list[Transaction] = field(default_factory=list)
    steps: list[dict[str, str]] = field(default_factory=list)
