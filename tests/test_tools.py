"""Tests for the agent's tools (search / aggregate)."""
from pathlib import Path

from spending_agent import tools
from spending_agent.store import load_transactions

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample" / "transactions.csv"


def _txs():
    return load_transactions(SAMPLE)


def test_search_by_category_and_month():
    txs = _txs()
    nov_groceries = tools.search_transactions(txs, category="groceries", year=2026, month=11)
    assert len(nov_groceries) == 7
    assert all(t.category == "groceries" and t.date.month == 11 for t in nov_groceries)


def test_total_matches_manual_sum():
    txs = _txs()
    subset = tools.search_transactions(txs, category="dining", year=2026, month=10)
    assert tools.total(subset) == 93.12
    assert tools.total(subset) == round(sum(t.amount for t in subset), 2)


def test_total_by_category_ordered():
    txs = _txs()
    by_cat = tools.total_by_category(tools.search_transactions(txs, year=2026, month=10))
    assert list(by_cat)[0] == "groceries"
    assert by_cat["groceries"] == 541.26


def test_monthly_totals():
    txs = _txs()
    monthly = tools.monthly_totals(tools.search_transactions(txs, category="groceries"))
    assert monthly == {(2026, 9): 569.61, (2026, 10): 541.26, (2026, 11): 783.39}


def test_top_transactions():
    txs = _txs()
    top = tools.top_transactions(tools.search_transactions(txs, year=2026, month=11), n=1)
    assert len(top) == 1
    assert top[0].merchant == "Costco" and top[0].amount == 163.5


def test_empty_search_totals_zero():
    assert tools.total([]) == 0.0
    assert tools.total_by_category([]) == {}
    assert tools.monthly_totals([]) == {}
    assert tools.top_transactions([], n=3) == []
