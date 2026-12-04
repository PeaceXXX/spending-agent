"""Generate the synthetic sample statement (deterministic, seed 42).

All merchants and amounts are invented. Nothing here is real financial
data — the file exists so the agent, evals, and tests run out of the box.
Re-run to regenerate:  python data/sample/generate.py
"""
import csv
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent / "transactions.csv"

# (merchant, min, max) per category; amounts are dollars spent.
VARIABLE = {
    "groceries": [("Trader Joe's", 35, 120), ("Safeway", 25, 110),
                  ("Whole Foods", 40, 140), ("Costco", 80, 220)],
    "dining": [("Chipotle", 11, 18), ("Starbucks", 5, 9), ("DoorDash", 18, 42),
               ("Blue Bottle Coffee", 6, 12), ("Shake Shack", 14, 26)],
    "transport": [("Uber", 12, 35), ("Lyft", 10, 28), ("Shell", 30, 55),
                  ("Clipper/BART", 3, 8)],
}
# Fixed recurring charges: (merchant, day-of-month, amount).
FIXED = {
    "subscriptions": [("Netflix", 15, 15.49), ("Spotify", 3, 11.99),
                      ("iCloud+", 7, 2.99)],
    "utilities": [("PG&E", 28, None), ("Xfinity", 10, 81.00)],
}

COUNTS_PER_MONTH = {"groceries": 7, "dining": 6, "transport": 3}
UTILITY_AMOUNTS = {"PG&E": (65, 145), "City Water": (28, 46)}


def main() -> None:
    rng = random.Random(42)
    rows = []
    for year, month in [(2026, 9), (2026, 10), (2026, 11)]:
        for category, count in COUNTS_PER_MONTH.items():
            days = sorted(rng.sample(range(1, 29), count))
            for day in days:
                merchant, lo, hi = rng.choice(VARIABLE[category])
                amount = round(rng.uniform(lo, hi), 2)
                rows.append((f"{year}-{month:02d}-{day:02d}", merchant,
                             category, f"{amount:.2f}",
                             f"{merchant} purchase"))
        for category, charges in FIXED.items():
            for merchant, day, amount in charges:
                if merchant == "PG&E":
                    amount = round(rng.uniform(*UTILITY_AMOUNTS["PG&E"]), 2)
                rows.append((f"{year}-{month:02d}-{day:02d}", merchant,
                             category, f"{amount:.2f}",
                             f"Monthly {merchant} charge"))
        # City Water in Sep and Nov only, to vary the months.
        if month in (9, 11):
            day = rng.randint(15, 22)
            amount = round(rng.uniform(*UTILITY_AMOUNTS["City Water"]), 2)
            rows.append((f"{year}-{month:02d}-{day:02d}", "City Water",
                         "utilities", f"{amount:.2f}", "Monthly water bill"))

    rows.sort()
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["date", "merchant", "category", "amount", "description"])
        writer.writerows(rows)
    print(f"wrote {len(rows)} transactions to {OUT}")


if __name__ == "__main__":
    main()
