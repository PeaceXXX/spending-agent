"""Intent planner: turn a plain-English question into a Plan.

Two paths:
- Demo / default: deterministic keyword rules. No key, no network, and
  every decision is explainable — the right default for v0.1.
- LLM: when a provider is given, ask the model (see prompts/planner.md)
  to output the same Plan as JSON. Any failure falls back to the rules,
  so a bad model response can never break the agent.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .models import CATEGORIES, INTENTS, Plan
from .providers import LLMProvider

# Month names (full + 3-letter abbreviations) -> number.
_MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

# Keywords that map a question to a spending category.
CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "groceries": ("grocer", "supermarket", "whole foods", "trader joe", "safeway", "costco"),
    "dining": ("dining", "restaurant", "food delivery", "doordash", "chipotle",
               "starbucks", "coffee", "takeout", "take-out", "eating out"),
    "transport": ("transport", "transit", "uber", "lyft", "gas", "fuel",
                  "bart", "clipper", "ride"),
    "subscriptions": ("subscription", "netflix", "spotify", "icloud", "streaming"),
    "utilities": ("utilit", "electric", "pg&e", "pge", "xfinity", "internet",
                  "water bill", "power bill"),
}

# The sample data covers 2026; a bare month name means that year.
_DEFAULT_YEAR = 2026


def _parse_month(text: str) -> tuple[int | None, int | None]:
    lowered = text.lower()
    year_match = re.search(r"\b(19|20)\d{2}\b", lowered)
    year = int(year_match.group(0)) if year_match else None
    for name, number in _MONTHS.items():
        if re.search(rf"\b{name}\b", lowered):
            return (year or _DEFAULT_YEAR), number
    return year, None


def _parse_category(text: str) -> str | None:
    lowered = text.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in lowered for kw in keywords):
            return category
    return None


def _rule_plan(question: str) -> Plan:
    """Deterministic planner: intent -> category -> month, in that order."""
    text = question.lower()
    year, month = _parse_month(question)
    category = _parse_category(question)

    if re.search(r"\bbiggest\b|\blargest\b|\bmost expensive\b", text):
        intent = "biggest_expense"
    elif re.search(r"\bmost on\b|\bspend the most\b|\btop categor", text):
        intent = "top_category"
    elif re.search(r"\bhow many\b|\bhow many times\b|\bcount\b", text):
        intent = "count"
    elif re.search(r"\baverage\b|\btypically\b|\bper month\b", text):
        intent = "average"
    elif re.search(r"\blist\b|\bshow me\b|\bshow\b", text):
        intent = "list"
    else:
        intent = "total"
    return Plan(intent=intent, category=category, year=year, month=month)


def _llm_plan(question: str, provider: LLMProvider) -> Plan | None:
    """Ask the model for a Plan as JSON; return None on any failure."""
    prompt_path = Path(__file__).resolve().parent.parent / "prompts" / "planner.md"
    template = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else (
        "Output JSON only: {\"intent\": ..., \"category\": ..., \"year\": ..., \"month\": ...}\n"
        "Question: {question}"
    )
    prompt = template.replace("{question}", question)
    try:
        raw = provider.complete(prompt)
        data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        intent = str(data.get("intent", "total"))
        if intent not in INTENTS:
            return None
        category = data.get("category")
        if category is not None and category not in CATEGORIES:
            category = None
        month = data.get("month")
        year = data.get("year")
        return Plan(
            intent=intent,
            category=category,
            year=int(year) if year else None,
            month=int(month) if month else None,
        )
    except Exception:
        return None


def plan(question: str, provider: LLMProvider | None = None) -> Plan:
    """Plan a question, preferring the LLM when a provider is available."""
    if provider is not None:
        llm = _llm_plan(question, provider)
        if llm is not None:
            return llm
    return _rule_plan(question)
