"""The agent's tools: pure functions over transactions.

The agent never reasons over raw CSV text directly. It calls these tools
(search -> aggregate) and composes the answer from their results, so every
number in an answer traces back to a concrete set of transactions.
"""
from __future__ import annotations

from .models import Transaction


def search_transactions(
    transactions: list[Transaction],
    category: str | None = None,
    year: int | None = None,
    month: int | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
) -> list[Transaction]:
    """Filter transactions by category and/or calendar month. Sorted by date."""
    out = []
    for tx in transactions:
        if category is not None and tx.category != category:
            continue
        if year is not None and tx.date.year != year:
            continue
        if month is not None and tx.date.month != month:
            continue
        if min_amount is not None and tx.amount < min_amount:
            continue
        if max_amount is not None and tx.amount > max_amount:
            continue
        out.append(tx)
    return out


def total(transactions: list[Transaction]) -> float:
    """Total dollars spent across the given transactions."""
    return round(sum(tx.amount for tx in transactions), 2)


def total_by_category(transactions: list[Transaction]) -> dict[str, float]:
    """Spend per category, highest first."""
    sums: dict[str, float] = {}
    for tx in transactions:
        sums[tx.category] = round(sums.get(tx.category, 0.0) + tx.amount, 2)
    return dict(sorted(sums.items(), key=lambda kv: kv[1], reverse=True))


def monthly_totals(
    transactions: list[Transaction],
) -> dict[tuple[int, int], float]:
    """Spend per (year, month), in chronological order."""
    sums: dict[tuple[int, int], float] = {}
    for tx in transactions:
        key = (tx.date.year, tx.date.month)
        sums[key] = round(sums.get(key, 0.0) + tx.amount, 2)
    return dict(sorted(sums.items()))


def top_transactions(transactions: list[Transaction], n: int = 1) -> list[Transaction]:
    """The n largest transactions, largest first."""
    return sorted(transactions, key=lambda tx: tx.amount, reverse=True)[:n]
