"""Answer composer: turn tool results into a cited plain-English answer.

Demo / default: deterministic templates. The numbers always come from the
tool results passed in — the composer never invents a figure.
LLM mode: the model drafts from the same tool results (prompts/answer.md);
any failure falls back to the templates.
"""
from __future__ import annotations

import json
from calendar import month_name
from pathlib import Path

from .models import Plan, Transaction
from .providers import LLMProvider


def _fmt(amount: float) -> str:
    return f"${amount:,.2f}"


def _period(plan: Plan) -> str:
    if plan.year and plan.month:
        return f"{month_name[plan.month]} {plan.year}"
    if plan.year:
        return str(plan.year)
    return "all time"


def _top_citations(transactions: list[Transaction], n: int = 3) -> str:
    top = sorted(transactions, key=lambda t: t.amount, reverse=True)[:n]
    return "; ".join(t.cite() for t in top)


def compose_demo(plan: Plan, results: dict) -> str:
    """Template answer from tool results. Deterministic, no LLM needed."""
    period = _period(plan)
    category = plan.category or "all categories"
    txs: list[Transaction] = results.get("transactions", [])

    if not txs and plan.intent != "top_category":
        scope = f" on {category}" if plan.category else ""
        return f"I found no spending{scope} in {period}, so there is nothing to add up."

    if plan.intent == "total":
        total = results["total"]
        lines = [
            f"You spent {_fmt(total)} on {category} in {period} "
            f"across {len(txs)} transaction{'s' if len(txs) != 1 else ''}."
        ]
        if len(txs) > 1:
            lines.append(f"Largest: {_top_citations(txs, 1)}.")
        if len(txs) > 2:
            rest = sorted(txs, key=lambda t: t.amount, reverse=True)[1:3]
            lines.append("Next largest: " + "; ".join(t.cite() for t in rest) + ".")
        return " ".join(lines)

    if plan.intent == "count":
        total = results["total"]
        lines = [f"You had {len(txs)} {category} payment{'s' if len(txs) != 1 else ''} "
                 f"in {period}, totaling {_fmt(total)}."]
        if txs:
            lines.append("Payments: " + "; ".join(t.cite() for t in txs) + ".")
        return " ".join(lines)

    if plan.intent == "biggest_expense":
        top = results["top"][0]
        return (f"Your biggest single expense in {period} was {_fmt(top.amount)} "
                f"at {top.merchant} on {top.date.isoformat()} ({top.category}).")

    if plan.intent == "top_category":
        by_cat: dict[str, float] = results["by_category"]
        if not by_cat:
            return f"I found no spending in {period}."
        top_cat, top_amount = next(iter(by_cat.items()))
        breakdown = ", ".join(f"{c}: {_fmt(a)}" for c, a in by_cat.items())
        return (f"In {period}, you spent the most on {top_cat}: {_fmt(top_amount)}. "
                f"Breakdown — {breakdown}.")

    if plan.intent == "list":
        total = results["total"]
        lines = [f"Here are your {category} payments in {period} ({len(txs)}):"]
        lines.extend(f"- {t.cite()}" for t in txs)
        lines.append(f"Total: {_fmt(total)}.")
        return "\n".join(lines)

    if plan.intent == "average":
        avg = results["average"]
        monthly = results["monthly"]
        parts = ", ".join(
            f"{month_name[m]} {_fmt(a)}" for (_, m), a in monthly.items()
        )
        return (f"Your average monthly spend on {category} was {_fmt(avg)}. "
                f"By month: {parts}.")

    return f"I found {len(txs)} matching transactions totaling {_fmt(results.get('total', 0.0))}."


def _serializable(results: dict) -> dict:
    out: dict = {}
    for key, value in results.items():
        if key == "transactions" or key == "top":
            out[key] = [t.cite() for t in value]
        elif key == "monthly":
            out[key] = {f"{y}-{m:02d}": a for (y, m), a in value.items()}
        else:
            out[key] = value
    return out


def compose(plan: Plan, results: dict, provider: LLMProvider | None = None) -> str:
    """Compose an answer, preferring the LLM when a provider is available."""
    if provider is not None:
        prompt_path = Path(__file__).resolve().parent.parent / "prompts" / "answer.md"
        if prompt_path.exists():
            template = prompt_path.read_text(encoding="utf-8")
            prompt = (
                template.replace("{question}", results.get("question", ""))
                .replace("{plan}", json.dumps(
                    {"intent": plan.intent, "category": plan.category,
                     "year": plan.year, "month": plan.month}))
                .replace("{results}", json.dumps(_serializable(results), indent=2))
            )
            try:
                return provider.complete(prompt)
            except Exception:
                pass
    return compose_demo(plan, results)
