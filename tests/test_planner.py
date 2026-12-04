"""Tests for the rule-based planner (demo mode)."""
from spending_agent.planner import plan


def test_total_groceries_november():
    p = plan("How much did I spend on groceries in November?")
    assert (p.intent, p.category, p.year, p.month) == ("total", "groceries", 2026, 11)


def test_biggest_expense():
    p = plan("What was my biggest single expense in November?")
    assert p.intent == "biggest_expense"
    assert (p.year, p.month) == (2026, 11)
    assert p.category is None


def test_count_subscriptions():
    p = plan("How many subscription payments did I have in September?")
    assert (p.intent, p.category, p.month) == ("count", "subscriptions", 9)


def test_top_category():
    p = plan("What did I spend the most on in October?")
    assert (p.intent, p.month) == ("top_category", 10)
    assert p.category is None


def test_list_utilities():
    p = plan("List my utility payments in November.")
    assert (p.intent, p.category, p.month) == ("list", "utilities", 11)


def test_average_no_month():
    p = plan("What was my average monthly spend on groceries?")
    assert (p.intent, p.category) == ("average", "groceries")
    assert p.month is None


def test_month_abbreviation():
    p = plan("How much did I spend on dining in Oct?")
    assert (p.intent, p.category, p.month) == ("total", "dining", 10)


def test_unknown_category_defaults_to_none():
    p = plan("How much did I spend in November?")
    assert p.category is None
    assert p.intent == "total"
