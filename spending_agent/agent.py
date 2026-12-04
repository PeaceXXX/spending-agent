"""The agent: a 4-step loop over the user's own spending data.

1. Plan — classify the question (intent, category, month).
2. Retrieve — search transactions with the tools.
3. Compute — aggregate (totals, counts, top category, averages).
4. Compose — answer in plain English, citing real transactions.

Demo mode runs steps 1 and 4 with deterministic rules; LLM mode lets a
language model do steps 1 and 4 (prompts/ directory) while steps 2-3 stay
exact, so the numbers are always computed, never hallucinated.
"""
from __future__ import annotations

from pathlib import Path

from . import tools
from .composer import compose
from .models import Answer, Plan
from .planner import plan as plan_question
from .providers import LLMProvider
from .store import load_transactions

_DEFAULT_DATA = (
    Path(__file__).resolve().parent.parent / "data" / "sample" / "transactions.csv"
)


class SpendingAgent:
    def __init__(self, data_path: str | Path | None = None,
                 provider: LLMProvider | None = None):
        self.data_path = Path(data_path) if data_path else _DEFAULT_DATA
        self.provider = provider
        self.transactions = load_transactions(self.data_path)

    def answer(self, question: str, verbose: bool = False) -> Answer:
        steps: list[dict[str, str]] = []

        # 1. Plan
        plan: Plan = plan_question(question, provider=self.provider)
        steps.append({"step": "plan",
                      "detail": f"intent={plan.intent} category={plan.category} "
                                f"period={plan.period_label()}"})

        # 2. Retrieve
        txs = tools.search_transactions(
            self.transactions,
            category=plan.category,
            year=plan.year,
            month=plan.month,
        )
        steps.append({"step": "retrieve",
                      "detail": f"found {len(txs)} matching transactions"})

        # 3. Compute
        results: dict = {"question": question, "transactions": txs,
                         "total": tools.total(txs)}
        if plan.intent == "biggest_expense":
            results["top"] = tools.top_transactions(txs, n=1)
        elif plan.intent == "top_category":
            results["by_category"] = tools.total_by_category(txs)
        elif plan.intent == "average":
            monthly = tools.monthly_totals(
                tools.search_transactions(self.transactions, category=plan.category)
            )
            results["monthly"] = monthly
            results["average"] = (
                round(sum(monthly.values()) / len(monthly), 2) if monthly else 0.0
            )
        steps.append({"step": "compute",
                      "detail": f"total=${results['total']:.2f}"})

        # 4. Compose
        text = compose(plan, results, provider=self.provider)
        steps.append({"step": "compose", "detail": "answer written with citations"})

        value, unit = self._value(plan, results)
        citations = results.get("top") or txs
        if plan.intent == "top_category" and results.get("by_category"):
            top_cat = next(iter(results["by_category"]))
            citations = tools.search_transactions(
                txs, category=top_cat)[:3]
        answer = Answer(text=text, value=value, unit=unit,
                        citations=list(citations), steps=steps)
        if verbose:
            for s in steps:
                print(f"[{s['step']}] {s['detail']}")
        return answer

    @staticmethod
    def _value(plan: Plan, results: dict) -> tuple[float | str | None, str | None]:
        if plan.intent == "total":
            return results["total"], "usd"
        if plan.intent == "count" or plan.intent == "list":
            return float(len(results["transactions"])), "count"
        if plan.intent == "biggest_expense":
            top = results.get("top") or []
            return (top[0].amount, "usd") if top else (None, None)
        if plan.intent == "top_category":
            by_cat = results.get("by_category") or {}
            return (next(iter(by_cat)), "category") if by_cat else (None, None)
        if plan.intent == "average":
            return results["average"], "usd"
        return None, None
