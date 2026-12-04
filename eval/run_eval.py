"""Run the golden Q&A set against the agent (demo mode) and report pass/fail.

Usage:  python eval/run_eval.py [--data PATH]
Exit code 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spending_agent.agent import SpendingAgent  # noqa: E402


def _matches(answer_value, expected, unit: str) -> bool:
    if unit == "category":
        return answer_value == expected
    if answer_value is None:
        return False
    return abs(float(answer_value) - float(expected)) <= 0.01


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the golden eval set.")
    parser.add_argument("--data", default=None, help="path to a statement CSV")
    args = parser.parse_args()

    here = Path(__file__).resolve().parent
    golden = json.loads((here / "golden.json").read_text(encoding="utf-8"))
    agent = SpendingAgent(data_path=args.data)

    passed = 0
    for case in golden["cases"]:
        answer = agent.answer(case["question"])
        ok = _matches(answer.value, case["expected_value"], case["unit"])
        passed += ok
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {case['id']}: {case['question']}")
        print(f"         expected {case['expected_value']} ({case['unit']}), "
              f"got {answer.value} ({answer.unit})")
        if not ok:
            print(f"         answer was: {answer.text}")
    print(f"\n{passed}/{len(golden['cases'])} passed")
    return 0 if passed == len(golden["cases"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
