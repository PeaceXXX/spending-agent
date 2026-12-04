# spending-agent

A personal-finance spending Q&A agent (v0.1). Ask a plain-English question
about your own spending and the agent answers it — with citations.

> **Personal project.** I built this to learn by doing: agent loops,
> prompt design, and evaluation for language-model pipelines. It is not
> production experience and not financial advice.

## What it does

```text
$ python -m spending_agent --demo "How much did I spend on groceries in November?"
You spent $783.39 on groceries in November 2026 across 7 transactions.
Largest: 2026-11-13 — Costco ($163.50). Next largest: 2026-11-17 — Costco ($154.08); 2026-11-16 — Costco ($133.43).
```

The agent runs a 4-step loop on every question:

1. **Plan** — classify the question into a structured plan
   (intent, category, month). Demo mode uses deterministic rules;
   LLM mode asks the model (see `prompts/planner.md`).
2. **Retrieve** — search the statement CSV with the `tools` module
   (`search_transactions`, `aggregate`).
3. **Compute** — totals, counts, top category, averages. Arithmetic is
   always exact code, never the model.
4. **Compose** — answer in plain English, citing the real transactions
   (date, merchant, amount) behind every number. Demo mode uses
   templates; LLM mode drafts from the same tool results
   (see `prompts/answer.md`).

Because steps 2–3 are code and step 4 can only use their output, the
agent cannot hallucinate a total — a wrong answer means a wrong plan,
which the eval catches.

## Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .            # stdlib only; no LLM dependency
pip install -e '.[dev]'     # + pytest

# Demo mode — no API key, no network. Runs on the synthetic sample data.
python -m spending_agent --demo "How much did I spend on dining in October?"
python -m spending_agent --demo --verbose "What did I spend the most on in October?"

# Your own data (same columns as data/sample/transactions.csv)
python -m spending_agent --demo --data statements.csv "List my utility payments in November."

# LLM mode — planner + composer via the Anthropic API
pip install -e '.[llm]'
export ANTHROPIC_API_KEY=...   # never commit this; see .gitignore
python -m spending_agent "How much did I spend on groceries in November?"
```

## Prompt design

Prompts are versioned files, not inline strings, so they can be reviewed
and A/B-tested like code:

- `prompts/planner.md` (v1) — classify a question into JSON
  `{intent, category, year, month}` with few-shot examples. The model
  only decides *what to look up*; it never sees the numbers first.
- `prompts/answer.md` (v1) — draft the answer from tool results only,
  with an explicit "never invent a number" instruction.

## Evaluation

`eval/golden.json` holds 8 golden Q&A cases (totals, counts, biggest
expense, top category, list, average) with expected values computed from
the sample data. The scorer runs the agent end to end and reports pass/fail:

```bash
python eval/run_eval.py        # 8/8 passed
python -m pytest               # 24 tests
```

If the sample data is regenerated (`python data/sample/generate.py`),
re-derive the golden values from the new CSV before trusting the eval.

## Project layout

```text
spending_agent/      agent loop: planner, tools, composer, providers, CLI
prompts/             versioned prompt templates (planner, answer)
data/sample/         SYNTHETIC statement CSV (65 transactions, Sep–Nov 2026)
                     + the generator script that made it
eval/                golden Q&A set + scorer
tests/               pytest suite
```

## Data

`data/sample/transactions.csv` is **synthetic** — invented merchants and
amounts across groceries, dining, transport, subscriptions, and utilities.
Never put real statements in this repo. `.gitignore` excludes `.env` and
API keys.

## Roadmap (deliberately not in v0.1)

- **Voice input** — speech-to-text for the question, TTS for the answer.
- **Better planning** — replace the keyword planner with a fine-tuned
  small classifier trained on labeled spending questions, and measure it
  against the rule baseline on the golden set.
- **Richer questions** — month-over-month comparisons, recurring-spend
  detection, budgets and alerts.
- **More tools** — merchant search, multi-file statements, date ranges.
