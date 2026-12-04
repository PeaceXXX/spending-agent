"""Tests for the CSV store."""
from pathlib import Path

import pytest

from spending_agent.models import CATEGORIES
from spending_agent.store import load_transactions

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "sample" / "transactions.csv"


def test_loads_sample_data():
    txs = load_transactions(SAMPLE)
    assert len(txs) == 65
    assert txs[0].date.isoformat() == "2026-09-01"
    assert txs[-1].date.isoformat() == "2026-11-28"
    assert {t.category for t in txs} == set(CATEGORIES)
    assert all(t.amount > 0 for t in txs)


def test_sorted_by_date():
    txs = load_transactions(SAMPLE)
    dates = [t.date for t in txs]
    assert dates == sorted(dates)


def test_unknown_category_rejected(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("date,merchant,category,amount,description\n"
                   "2026-11-01,Shop,shopping,10.00,x\n")
    with pytest.raises(ValueError, match="unknown category"):
        load_transactions(bad)


def test_missing_columns_rejected(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("date,merchant,amount\n2026-11-01,Shop,10.00\n")
    with pytest.raises(ValueError, match="must have columns"):
        load_transactions(bad)
