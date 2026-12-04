"""End-to-end tests: the agent answers the golden questions in demo mode."""
import json
from pathlib import Path

from spending_agent.agent import SpendingAgent

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = json.loads((ROOT / "eval" / "golden.json").read_text(encoding="utf-8"))


def _agent():
    return SpendingAgent()


def test_golden_cases():
    agent = _agent()
    for case in GOLDEN["cases"]:
        answer = agent.answer(case["question"])
        if case["unit"] == "category":
            assert answer.value == case["expected_value"], case["id"]
        else:
            assert answer.value is not None, case["id"]
            assert abs(float(answer.value) - float(case["expected_value"])) <= 0.01, case["id"]
        assert answer.unit == case["unit"], case["id"]


def test_answer_cites_real_transactions():
    answer = _agent().answer("How much did I spend on groceries in November?")
    assert "$783.39" in answer.text
    assert "2026-11" in answer.text  # citations carry real dates
    assert len(answer.citations) == 7


def test_no_match_is_honest():
    answer = _agent().answer("How much did I spend on groceries in January?")
    assert answer.value == 0.0
    assert "no spending" in answer.text.lower()


def test_steps_trace_the_loop():
    answer = _agent().answer("How much did I spend on dining in October?")
    assert [s["step"] for s in answer.steps] == ["plan", "retrieve", "compute", "compose"]
