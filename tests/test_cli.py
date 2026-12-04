"""CLI smoke tests (demo mode only — no network, no key)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run(*args: str):
    return subprocess.run(
        [sys.executable, "-m", "spending_agent", *args],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
    )


def test_cli_demo_answers_with_citation():
    result = _run("--demo", "How much did I spend on groceries in November?")
    assert result.returncode == 0
    assert "$783.39" in result.stdout
    assert "2026-11" in result.stdout


def test_cli_verbose_shows_steps():
    result = _run("--demo", "--verbose", "How much did I spend on dining in October?")
    assert result.returncode == 0
    assert "[plan]" in result.stdout and "[retrieve]" in result.stdout
    assert "$93.12" in result.stdout
