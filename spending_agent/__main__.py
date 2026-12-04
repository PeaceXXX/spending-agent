"""CLI: python -m spending_agent "How much did I spend on groceries in November?"

Modes:
- --demo (default when no key is set): deterministic rules, no LLM, no network.
- LLM mode: set ANTHROPIC_API_KEY and install the llm extra
  (pip install 'spending-agent[llm]'); the planner and composer then use
  the model, while retrieval and arithmetic stay exact.
"""
from __future__ import annotations

import argparse
import os
import sys

from .agent import SpendingAgent
from .providers import AnthropicProvider


def build_agent(data: str | None, demo: bool) -> SpendingAgent:
    provider = None
    if not demo and os.environ.get("ANTHROPIC_API_KEY"):
        try:
            provider = AnthropicProvider()
        except (ImportError, ValueError) as exc:
            print(f"note: LLM mode unavailable ({exc}); using demo mode.",
                  file=sys.stderr)
    if provider is None:
        mode = "demo" if demo else "demo (no ANTHROPIC_API_KEY set)"
        print(f"running in {mode} mode — no LLM calls.", file=sys.stderr)
    return SpendingAgent(data_path=data, provider=provider)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="spending_agent",
        description="Ask plain-English questions about your spending.",
    )
    parser.add_argument("question", help="e.g. 'How much did I spend on dining in October?'")
    parser.add_argument("--data", default=None,
                        help="path to a statement CSV (default: data/sample/transactions.csv)")
    parser.add_argument("--demo", action="store_true",
                        help="force demo mode (deterministic, no API key, no network)")
    parser.add_argument("--verbose", action="store_true",
                        help="print each agent step as it runs")
    args = parser.parse_args(argv)

    agent = build_agent(args.data, args.demo)
    answer = agent.answer(args.question, verbose=args.verbose)
    print(answer.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
