"""Load statement transactions from CSV (stdlib only)."""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from .models import CATEGORIES, Transaction


def load_transactions(path: str | Path) -> list[Transaction]:
    """Read a CSV with columns: date, merchant, category, amount, description.

    Dates are YYYY-MM-DD. Amounts are positive dollars spent.
    Raises ValueError on unknown categories or malformed rows.
    """
    path = Path(path)
    transactions: list[Transaction] = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"date", "merchant", "category", "amount"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(f"CSV must have columns {sorted(required)}; got {reader.fieldnames}")
        for lineno, row in enumerate(reader, start=2):
            category = row["category"].strip().lower()
            if category not in CATEGORIES:
                raise ValueError(f"line {lineno}: unknown category {category!r}")
            try:
                tx_date = date.fromisoformat(row["date"].strip())
                amount = float(row["amount"])
            except ValueError as exc:
                raise ValueError(f"line {lineno}: bad date/amount: {exc}") from exc
            transactions.append(
                Transaction(
                    date=tx_date,
                    merchant=row["merchant"].strip(),
                    category=category,
                    amount=amount,
                    description=(row.get("description") or "").strip(),
                )
            )
    transactions.sort(key=lambda t: t.date)
    return transactions


def month_range(transactions: list[Transaction]) -> tuple[date, date] | None:
    """(first, last) transaction dates, or None for an empty list."""
    if not transactions:
        return None
    return transactions[0].date, transactions[-1].date
